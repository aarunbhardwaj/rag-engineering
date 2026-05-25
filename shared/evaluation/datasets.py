"""
RAG Evaluation Datasets and Synthetic Data Generation

This module provides tools for creating, managing, and generating evaluation datasets
for RAG systems, including synthetic data generation and benchmark dataset loaders.
"""

import json
import random
import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple, Set
from pathlib import Path
from datetime import datetime
import numpy as np
from itertools import combinations

from ..corpus import DOCUMENTS


@dataclass
class EvaluationQuery:
    """Individual evaluation query with ground truth"""
    id: str
    question: str
    relevant_document_ids: List[str]
    ground_truth_answer: Optional[str] = None
    difficulty: str = "medium"  # easy, medium, hard
    query_type: str = "factual"  # factual, analytical, multi-hop, etc.
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass 
class EvaluationDataset:
    """Collection of evaluation queries with metadata"""
    dataset_id: str
    name: str
    description: str
    queries: List[EvaluationQuery]
    source_corpus: str
    version: str = "1.0"
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def save_to_json(self, file_path: Path):
        """Save dataset to JSON file"""
        data = {
            "dataset_id": self.dataset_id,
            "name": self.name,
            "description": self.description,
            "source_corpus": self.source_corpus,
            "version": self.version,
            "created_at": self.created_at.isoformat(),
            "metadata": self.metadata,
            "queries": [
                {
                    "id": q.id,
                    "question": q.question,
                    "relevant_document_ids": q.relevant_document_ids,
                    "ground_truth_answer": q.ground_truth_answer,
                    "difficulty": q.difficulty,
                    "query_type": q.query_type,
                    "metadata": q.metadata
                }
                for q in self.queries
            ]
        }
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
            
    @classmethod
    def from_json(cls, file_path: Path) -> 'EvaluationDataset':
        """Load dataset from JSON file"""
        with open(file_path, 'r') as f:
            data = json.load(f)
            
        queries = [
            EvaluationQuery(
                id=q['id'],
                question=q['question'],
                relevant_document_ids=q['relevant_document_ids'],
                ground_truth_answer=q.get('ground_truth_answer'),
                difficulty=q.get('difficulty', 'medium'),
                query_type=q.get('query_type', 'factual'),
                metadata=q.get('metadata', {})
            )
            for q in data['queries']
        ]
        
        return cls(
            dataset_id=data['dataset_id'],
            name=data['name'],
            description=data['description'],
            queries=queries,
            source_corpus=data['source_corpus'],
            version=data.get('version', '1.0'),
            created_at=datetime.fromisoformat(data.get('created_at', datetime.now().isoformat())),
            metadata=data.get('metadata', {})
        )
        
    def filter_by_difficulty(self, difficulty: str) -> 'EvaluationDataset':
        """Create new dataset with queries of specific difficulty"""
        filtered_queries = [q for q in self.queries if q.difficulty == difficulty]
        
        return EvaluationDataset(
            dataset_id=f"{self.dataset_id}_{difficulty}",
            name=f"{self.name} ({difficulty})",
            description=f"{self.description} - {difficulty} difficulty only",
            queries=filtered_queries,
            source_corpus=self.source_corpus,
            version=self.version,
            metadata={**self.metadata, "filtered_by": "difficulty", "filter_value": difficulty}
        )
        
    def filter_by_type(self, query_type: str) -> 'EvaluationDataset':
        """Create new dataset with queries of specific type"""
        filtered_queries = [q for q in self.queries if q.query_type == query_type]
        
        return EvaluationDataset(
            dataset_id=f"{self.dataset_id}_{query_type}",
            name=f"{self.name} ({query_type})",
            description=f"{self.description} - {query_type} queries only",
            queries=filtered_queries,
            source_corpus=self.source_corpus,
            version=self.version,
            metadata={**self.metadata, "filtered_by": "query_type", "filter_value": query_type}
        )
        
    def get_statistics(self) -> Dict[str, Any]:
        """Get dataset statistics"""
        difficulties = [q.difficulty for q in self.queries]
        query_types = [q.query_type for q in self.queries]
        
        return {
            "total_queries": len(self.queries),
            "difficulty_distribution": {
                difficulty: difficulties.count(difficulty) 
                for difficulty in set(difficulties)
            },
            "query_type_distribution": {
                qtype: query_types.count(qtype)
                for qtype in set(query_types)
            },
            "avg_relevant_docs": np.mean([len(q.relevant_document_ids) for q in self.queries]),
            "has_ground_truth": sum(1 for q in self.queries if q.ground_truth_answer is not None)
        }


class QueryGenerator(ABC):
    """Abstract base class for query generators"""
    
    @abstractmethod
    def generate_queries(self, documents: List[Dict], 
                        num_queries: int) -> List[EvaluationQuery]:
        """Generate evaluation queries from documents"""
        pass


class FactualQueryGenerator(QueryGenerator):
    """Generates factual queries from document content"""
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
        
    def generate_queries(self, documents: List[Dict], 
                        num_queries: int) -> List[EvaluationQuery]:
        """Generate factual queries using templates or LLM"""
        queries = []
        
        # Template-based generation (fallback when no LLM available)
        if not self.llm_client:
            queries.extend(self._generate_template_queries(documents, num_queries))
        else:
            queries.extend(self._generate_llm_queries(documents, num_queries))
            
        return queries[:num_queries]
        
    def _generate_template_queries(self, documents: List[Dict], 
                                 num_queries: int) -> List[EvaluationQuery]:
        """Generate queries using predefined templates"""
        templates = [
            "How does {concept} work?",
            "What is {concept}?", 
            "How to {action}?",
            "What are the steps to {action}?",
            "Why does {problem} occur?",
            "How to fix {problem}?",
            "What features are available in {product}?",
            "How to configure {feature}?"
        ]
        
        queries = []
        concepts = self._extract_concepts(documents)
        
        for i in range(min(num_queries, len(concepts) * len(templates))):
            template = random.choice(templates)
            concept = random.choice(concepts)
            
            # Simple template filling
            if "{concept}" in template:
                question = template.format(concept=concept['term'])
            elif "{action}" in template:
                question = template.format(action=concept['term'])
            elif "{problem}" in template:
                question = template.format(problem=concept['term'])  
            elif "{product}" in template:
                question = template.format(product="Orion Analytics")
            elif "{feature}" in template:
                question = template.format(feature=concept['term'])
            else:
                question = template
                
            # Find relevant documents
            relevant_docs = [doc['id'] for doc in documents 
                           if concept['term'].lower() in doc['content'].lower()]
            
            if relevant_docs:
                query_id = hashlib.md5(question.encode()).hexdigest()[:8]
                queries.append(EvaluationQuery(
                    id=f"factual_{query_id}",
                    question=question,
                    relevant_document_ids=relevant_docs[:3],  # Limit to top 3
                    difficulty=random.choice(["easy", "medium"]),
                    query_type="factual"
                ))
                
        return queries
        
    def _extract_concepts(self, documents: List[Dict]) -> List[Dict[str, str]]:
        """Extract key concepts from documents"""
        concepts = []
        
        # Simple keyword extraction
        keywords = [
            "anomaly detection", "data connector", "dashboard", "export",
            "API", "authentication", "configuration", "setup", "troubleshooting",
            "error", "timeout", "performance", "analytics", "visualization"
        ]
        
        for keyword in keywords:
            for doc in documents:
                if keyword.lower() in doc['content'].lower():
                    concepts.append({
                        'term': keyword,
                        'source_doc': doc['id']
                    })
                    break
                    
        return concepts
        
    def _generate_llm_queries(self, documents: List[Dict], 
                            num_queries: int) -> List[EvaluationQuery]:
        """Generate queries using LLM"""
        # This would use the LLM to generate more sophisticated queries
        # For now, fall back to template-based generation
        return self._generate_template_queries(documents, num_queries)


class MultiHopQueryGenerator(QueryGenerator):
    """Generates multi-hop reasoning queries that require multiple documents"""
    
    def generate_queries(self, documents: List[Dict], 
                        num_queries: int) -> List[EvaluationQuery]:
        """Generate multi-hop queries requiring information synthesis"""
        queries = []
        
        # Group documents by source
        docs_by_source = {}
        for doc in documents:
            source = doc['source']
            if source not in docs_by_source:
                docs_by_source[source] = []
            docs_by_source[source].append(doc)
        
        # Generate queries that span multiple sources
        multi_hop_templates = [
            "What features were introduced after version {version} and how do they relate to {concept}?",
            "How has {concept} evolved from the initial release to the latest version?",
            "What troubleshooting steps apply to {concept} and what are the known issues?",
            "Compare the {concept1} and {concept2} features in terms of functionality.",
            "What are the dependencies between {feature1} and {feature2}?"
        ]
        
        for i in range(min(num_queries, 20)):
            template = random.choice(multi_hop_templates)
            
            # Select random elements for template
            version = f"v2.{random.randint(3, 8)}"
            concepts = ["anomaly detection", "dashboard", "data connector", "export", "API"]
            concept = random.choice(concepts)
            
            if "{version}" in template and "{concept}" in template:
                question = template.format(version=version, concept=concept)
                # Find relevant docs across changelog and product docs
                relevant_docs = []
                for doc in documents:
                    if (version in doc['content'] or concept.lower() in doc['content'].lower()):
                        relevant_docs.append(doc['id'])
            elif "{concept1}" in template and "{concept2}" in template:
                concept1, concept2 = random.sample(concepts, 2)
                question = template.format(concept1=concept1, concept2=concept2)
                relevant_docs = []
                for doc in documents:
                    if (concept1.lower() in doc['content'].lower() or 
                        concept2.lower() in doc['content'].lower()):
                        relevant_docs.append(doc['id'])
            else:
                continue
                
            if len(relevant_docs) >= 2:  # Multi-hop requires multiple docs
                query_id = hashlib.md5(question.encode()).hexdigest()[:8]
                queries.append(EvaluationQuery(
                    id=f"multihop_{query_id}",
                    question=question,
                    relevant_document_ids=relevant_docs[:4],
                    difficulty="hard",
                    query_type="multi-hop"
                ))
                
        return queries


class AnalyticalQueryGenerator(QueryGenerator):
    """Generates analytical queries requiring reasoning and analysis"""
    
    def generate_queries(self, documents: List[Dict], 
                        num_queries: int) -> List[EvaluationQuery]:
        """Generate analytical queries"""
        queries = []
        
        analytical_templates = [
            "What are the pros and cons of using {feature}?",
            "When should you choose {option1} over {option2}?",
            "What are the potential risks of {action}?",
            "How does {concept} impact system performance?",
            "What are the best practices for {task}?",
            "What factors should be considered when {deciding}?"
        ]
        
        features = ["anomaly detection", "custom dashboards", "data connectors", "API access"]
        actions = ["enabling real-time alerts", "configuring data sources", "exporting large datasets"]
        
        for i in range(min(num_queries, len(analytical_templates) * 3)):
            template = random.choice(analytical_templates)
            
            if "{feature}" in template:
                feature = random.choice(features)
                question = template.format(feature=feature)
                search_term = feature
            elif "{option1}" in template and "{option2}" in template:
                option1, option2 = random.sample(features, 2)
                question = template.format(option1=option1, option2=option2)
                search_term = f"{option1} {option2}"
            elif "{action}" in template:
                action = random.choice(actions)
                question = template.format(action=action)
                search_term = action
            elif "{concept}" in template:
                concept = random.choice(features)
                question = template.format(concept=concept)
                search_term = concept
            else:
                continue
                
            # Find relevant documents
            relevant_docs = []
            for doc in documents:
                if any(term.lower() in doc['content'].lower() 
                      for term in search_term.split()):
                    relevant_docs.append(doc['id'])
                    
            if relevant_docs:
                query_id = hashlib.md5(question.encode()).hexdigest()[:8]
                queries.append(EvaluationQuery(
                    id=f"analytical_{query_id}",
                    question=question,
                    relevant_document_ids=relevant_docs[:3],
                    difficulty=random.choice(["medium", "hard"]),
                    query_type="analytical"
                ))
                
        return queries


class SyntheticDataGenerator:
    """Main class for generating synthetic evaluation datasets"""
    
    def __init__(self, llm_client=None):
        self.generators = {
            'factual': FactualQueryGenerator(llm_client),
            'multi-hop': MultiHopQueryGenerator(),
            'analytical': AnalyticalQueryGenerator()
        }
        
    def generate_dataset(self, 
                        dataset_id: str,
                        name: str,
                        description: str,
                        source_documents: Optional[List[Dict]] = None,
                        query_distribution: Optional[Dict[str, int]] = None) -> EvaluationDataset:
        """
        Generate a complete evaluation dataset.
        
        Args:
            dataset_id: Unique identifier for the dataset
            name: Human-readable name
            description: Dataset description
            source_documents: Documents to generate queries from (defaults to DOCUMENTS)
            query_distribution: Number of queries per type (defaults to balanced)
            
        Returns:
            Generated EvaluationDataset
        """
        if source_documents is None:
            source_documents = DOCUMENTS
            
        if query_distribution is None:
            query_distribution = {
                'factual': 20,
                'multi-hop': 10,
                'analytical': 10
            }
            
        all_queries = []
        
        for query_type, count in query_distribution.items():
            if query_type in self.generators:
                generator = self.generators[query_type]
                queries = generator.generate_queries(source_documents, count)
                all_queries.extend(queries)
                
        # Shuffle to mix query types
        random.shuffle(all_queries)
        
        return EvaluationDataset(
            dataset_id=dataset_id,
            name=name,
            description=description,
            queries=all_queries,
            source_corpus="orion_analytics",
            metadata={
                'generation_method': 'synthetic',
                'query_distribution': query_distribution,
                'source_document_count': len(source_documents)
            }
        )
        
    def generate_adversarial_queries(self, base_dataset: EvaluationDataset, 
                                   num_queries: int = 10) -> List[EvaluationQuery]:
        """Generate adversarial queries designed to test edge cases"""
        adversarial_queries = []
        
        # Query types designed to be challenging
        adversarial_templates = [
            "What information is NOT available about {concept}?",
            "Find contradictions in the documentation about {feature}.",
            "What happens if you {invalid_action}?",
            "Compare {concept} with something not mentioned in the docs.",
            "What are the exact steps for a process not documented?"
        ]
        
        concepts = ["anomaly detection", "data export", "API authentication"]
        invalid_actions = ["delete all data", "bypass security", "override system limits"]
        
        for i in range(min(num_queries, len(adversarial_templates))):
            template = adversarial_templates[i % len(adversarial_templates)]
            
            if "{concept}" in template:
                concept = random.choice(concepts)
                question = template.format(concept=concept)
            elif "{feature}" in template:
                feature = random.choice(concepts)
                question = template.format(feature=feature)
            elif "{invalid_action}" in template:
                action = random.choice(invalid_actions)
                question = template.format(invalid_action=action)
            else:
                question = template
                
            # These queries intentionally have empty or minimal relevant docs
            query_id = hashlib.md5(question.encode()).hexdigest()[:8]
            adversarial_queries.append(EvaluationQuery(
                id=f"adversarial_{query_id}",
                question=question,
                relevant_document_ids=[],  # Intentionally empty for edge case testing
                difficulty="hard",
                query_type="adversarial",
                metadata={"type": "edge_case"}
            ))
            
        return adversarial_queries


def load_benchmark_dataset(dataset_name: str, 
                          datasets_dir: Path = Path("datasets/evaluation-sets")) -> EvaluationDataset:
    """
    Load a benchmark dataset by name.
    
    Args:
        dataset_name: Name of the dataset to load
        datasets_dir: Directory containing evaluation datasets
        
    Returns:
        Loaded EvaluationDataset
    """
    dataset_path = datasets_dir / f"{dataset_name}.json"
    
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset {dataset_name} not found at {dataset_path}")
        
    return EvaluationDataset.from_json(dataset_path)


def create_standard_datasets(output_dir: Path):
    """Create and save standard evaluation datasets"""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    generator = SyntheticDataGenerator()
    
    # Basic dataset - balanced across query types
    basic_dataset = generator.generate_dataset(
        dataset_id="orion_basic",
        name="Orion Analytics Basic Evaluation",
        description="Balanced evaluation dataset covering factual, multi-hop, and analytical queries",
        query_distribution={'factual': 15, 'multi-hop': 8, 'analytical': 7}
    )
    basic_dataset.save_to_json(output_dir / "orion_basic.json")
    
    # Factual-focused dataset
    factual_dataset = generator.generate_dataset(
        dataset_id="orion_factual", 
        name="Orion Analytics Factual Queries",
        description="Dataset focused on factual information retrieval",
        query_distribution={'factual': 25, 'multi-hop': 0, 'analytical': 5}
    )
    factual_dataset.save_to_json(output_dir / "orion_factual.json")
    
    # Complex reasoning dataset
    reasoning_dataset = generator.generate_dataset(
        dataset_id="orion_reasoning",
        name="Orion Analytics Complex Reasoning", 
        description="Dataset focused on multi-hop and analytical reasoning",
        query_distribution={'factual': 5, 'multi-hop': 15, 'analytical': 15}
    )
    reasoning_dataset.save_to_json(output_dir / "orion_reasoning.json")
    
    print(f"Created standard datasets in {output_dir}")
    print(f"- Basic: {len(basic_dataset.queries)} queries")
    print(f"- Factual: {len(factual_dataset.queries)} queries") 
    print(f"- Reasoning: {len(reasoning_dataset.queries)} queries")


if __name__ == "__main__":
    # Example usage
    datasets_dir = Path("../datasets/evaluation-sets")
    create_standard_datasets(datasets_dir)