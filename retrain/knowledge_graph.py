"""
Knowledge Graph: Captures relations between vulnerabilities for enhanced reasoning
"""

import logging
from typing import Dict, List, Set, Optional, Tuple
import networkx as nx
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class KnowledgeGraph:
    """Graph-based knowledge representation of vulnerabilities and their relationships"""

    def __init__(self):
        """Initialize the knowledge graph"""
        self.graph = nx.DiGraph()
        self.node_data = {}
        logger.info("Initialized knowledge graph")

    def add_vulnerability_node(self, vuln_type: str, properties: Dict = None):
        """
        Add a vulnerability type as a node

        Args:
            vuln_type: Type of vulnerability (e.g., sql_injection, xss)
            properties: Dictionary of node properties
        """
        try:
            if properties is None:
                properties = {}

            properties.update({
                "created_at": datetime.now().isoformat(),
                "occurrence_count": properties.get("occurrence_count", 0),
                "avg_confidence": properties.get("avg_confidence", 0.0),
                "avg_risk_level": properties.get("avg_risk_level", "MEDIUM")
            })

            self.graph.add_node(vuln_type, **properties)
            self.node_data[vuln_type] = properties
            logger.debug(f"Added vulnerability node: {vuln_type}")
        except Exception as e:
            logger.error(f"Error adding vulnerability node: {e}")

    def add_relationship(self, source: str, target: str, relation_type: str, 
                        weight: float = 1.0, properties: Dict = None):
        """
        Add a relationship between two vulnerabilities

        Args:
            source: Source vulnerability type
            target: Target vulnerability type
            relation_type: Type of relationship (similar_to, fixes, mitigated_by, etc.)
            weight: Weight of the relationship
            properties: Additional properties
        """
        try:
            if properties is None:
                properties = {}

            properties["relation_type"] = relation_type
            properties["weight"] = weight
            properties["created_at"] = datetime.now().isoformat()

            self.graph.add_edge(source, target, **properties)
            logger.debug(f"Added relationship: {source} -[{relation_type}]-> {target}")
        except Exception as e:
            logger.error(f"Error adding relationship: {e}")

    def get_similar_vulnerabilities(self, vuln_type: str, max_distance: int = 2) -> List[Dict]:
        """
        Find similar or related vulnerabilities using graph traversal

        Args:
            vuln_type: Starting vulnerability type
            max_distance: Maximum graph distance to traverse

        Returns:
            List of related vulnerabilities with their relationship paths
        """
        try:
            similar = []
            visited = set()

            def traverse(current, depth):
                if depth > max_distance or current in visited:
                    return
                visited.add(current)

                # Get neighbors with 'similar_to' relationships
                for neighbor in self.graph.neighbors(current):
                    edge_data = self.graph.edges[current, neighbor]
                    if edge_data.get("relation_type") == "similar_to":
                        if neighbor not in visited:
                            similar.append({
                                "vulnerability": neighbor,
                                "relation": "similar_to",
                                "weight": edge_data.get("weight", 1.0),
                                "distance": depth + 1
                            })
                            traverse(neighbor, depth + 1)

            traverse(vuln_type, 1)
            return sorted(similar, key=lambda x: (x["distance"], -x["weight"]))
        except Exception as e:
            logger.error(f"Error finding similar vulnerabilities: {e}")
            return []

    def get_fix_suggestions(self, vuln_type: str) -> List[Dict]:
        """
        Get mitigation/fix suggestions for a vulnerability

        Args:
            vuln_type: Vulnerability type

        Returns:
            List of fixes and mitigations
        """
        try:
            fixes = []
            for target in self.graph.successors(vuln_type):
                edge_data = self.graph.edges[vuln_type, target]
                relation = edge_data.get("relation_type")
                
                if relation in ["fixes", "mitigated_by", "prevented_by"]:
                    fixes.append({
                        "fix": target,
                        "relation": relation,
                        "weight": edge_data.get("weight", 1.0),
                        "description": edge_data.get("description", "")
                    })

            return sorted(fixes, key=lambda x: -x["weight"])
        except Exception as e:
            logger.error(f"Error getting fix suggestions: {e}")
            return []

    def find_attack_patterns(self, vuln_type: str) -> List[Dict]:
        """
        Find attack patterns that leverage this vulnerability

        Args:
            vuln_type: Vulnerability type

        Returns:
            List of related attack patterns
        """
        try:
            patterns = []
            for target in self.graph.successors(vuln_type):
                edge_data = self.graph.edges[vuln_type, target]
                if edge_data.get("relation_type") == "exploited_by":
                    patterns.append({
                        "pattern": target,
                        "description": edge_data.get("description", "")
                    })
            return patterns
        except Exception as e:
            logger.error(f"Error finding attack patterns: {e}")
            return []

    def update_node_statistics(self, vuln_type: str, confidence: float, risk_level: str):
        """
        Update node statistics based on new prediction

        Args:
            vuln_type: Vulnerability type
            confidence: Prediction confidence
            risk_level: Assessed risk level
        """
        try:
            if vuln_type not in self.graph:
                self.add_vulnerability_node(vuln_type)

            node_data = self.graph.nodes[vuln_type]
            occurrence_count = node_data.get("occurrence_count", 0) + 1
            
            # Update average confidence
            old_avg_conf = node_data.get("avg_confidence", 0.0)
            new_avg_conf = (old_avg_conf * (occurrence_count - 1) + confidence) / occurrence_count

            self.graph.nodes[vuln_type]["occurrence_count"] = occurrence_count
            self.graph.nodes[vuln_type]["avg_confidence"] = new_avg_conf
            self.graph.nodes[vuln_type]["last_seen"] = datetime.now().isoformat()

            logger.debug(f"Updated statistics for {vuln_type}: occurrences={occurrence_count}, avg_conf={new_avg_conf:.2f}")
        except Exception as e:
            logger.error(f"Error updating node statistics: {e}")

    def initialize_vulnerability_graph(self):
        """Initialize with common vulnerabilities and their relationships"""
        try:
            # Add vulnerability nodes
            vulnerabilities = [
                "sql_injection",
                "xss",
                "csrf",
                "rce",
                "path_traversal",
                "command_injection",
                "ldap_injection",
                "xml_injection",
                "insecure_deserialization",
                "unsafe_crypto"
            ]

            for vuln in vulnerabilities:
                self.add_vulnerability_node(vuln, {"occurrence_count": 0})

            # Add similarity relationships
            similarity_pairs = [
                ("sql_injection", "ldap_injection"),
                ("sql_injection", "command_injection"),
                ("xss", "html_injection"),
                ("command_injection", "rce"),
                ("path_traversal", "directory_traversal"),
            ]

            for source, target in similarity_pairs:
                if target in vulnerabilities or target in self.graph:
                    self.add_relationship(source, target, "similar_to", weight=0.8)

            # Add mitigation relationships
            mitigations = [
                ("sql_injection", "parameterized_queries"),
                ("xss", "input_sanitization"),
                ("csrf", "csrf_token_validation"),
                ("rce", "code_isolation"),
                ("path_traversal", "input_validation"),
            ]

            for vuln, mitigation in mitigations:
                self.add_relationship(vuln, mitigation, "mitigated_by", weight=1.0)

            logger.info("Initialized vulnerability graph with common relationships")
        except Exception as e:
            logger.error(f"Error initializing vulnerability graph: {e}")

    def export_to_json(self, filepath: str):
        """
        Export graph to JSON format

        Args:
            filepath: Path to save JSON file
        """
        try:
            graph_data = {
                "nodes": [
                    {
                        "id": node,
                        "data": self.graph.nodes[node]
                    }
                    for node in self.graph.nodes()
                ],
                "edges": [
                    {
                        "source": source,
                        "target": target,
                        "data": edge_data
                    }
                    for source, target, edge_data in self.graph.edges(data=True)
                ]
            }

            with open(filepath, 'w') as f:
                json.dump(graph_data, f, indent=2, default=str)

            logger.info(f"Exported graph to {filepath}")
        except Exception as e:
            logger.error(f"Error exporting graph: {e}")

    def import_from_json(self, filepath: str):
        """
        Import graph from JSON format

        Args:
            filepath: Path to JSON file
        """
        try:
            with open(filepath, 'r') as f:
                graph_data = json.load(f)

            for node in graph_data.get("nodes", []):
                self.add_vulnerability_node(node["id"], node.get("data", {}))

            for edge in graph_data.get("edges", []):
                edge_data = edge.get("data", {})
                self.add_relationship(
                    edge["source"],
                    edge["target"],
                    edge_data.get("relation_type", "related"),
                    weight=edge_data.get("weight", 1.0),
                    properties=edge_data
                )

            logger.info(f"Imported graph from {filepath}")
        except Exception as e:
            logger.error(f"Error importing graph: {e}")

    def get_graph_stats(self) -> Dict:
        """
        Get statistics about the knowledge graph

        Returns:
            Dictionary with graph statistics
        """
        return {
            "num_nodes": self.graph.number_of_nodes(),
            "num_edges": self.graph.number_of_edges(),
            "density": nx.density(self.graph),
            "avg_clustering": nx.average_clustering(self.graph.to_undirected()),
            "most_connected": max(self.graph.degree(), key=lambda x: x[1])[0] if self.graph.nodes() else None
        }
