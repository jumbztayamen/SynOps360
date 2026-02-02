"""
SynOPS360 API - Risk Scoring Service
"""
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from pydantic import BaseModel


class RiskFactor(BaseModel):
    """Individual risk factor."""
    
    name: str
    weight: int  # 1-10
    score: int  # 0-100
    description: str


class RiskAssessment(BaseModel):
    """Complete risk assessment result."""
    
    total_score: int  # 0-100
    risk_level: str  # MINIMAL, LOW, MEDIUM, HIGH, CRITICAL
    factors: List[RiskFactor]
    recommendations: List[str]


class RiskScoringService:
    """Service for calculating change risk scores."""
    
    # Risk factor weights
    WEIGHTS = {
        "scope": 3,           # How many systems affected
        "complexity": 3,      # Technical complexity
        "rollback": 2,        # Rollback capability
        "timing": 2,          # Change window timing
        "history": 2,         # Past change success rate
        "testing": 2,         # Testing coverage
        "dependencies": 2,    # External dependencies
        "data_impact": 2,     # Impact on data
        "downtime": 2,        # Expected downtime
    }
    
    @classmethod
    def calculate_risk_score(
        cls,
        scope_score: int = 50,
        complexity_score: int = 50,
        has_rollback_plan: bool = True,
        is_maintenance_window: bool = True,
        has_testing: bool = True,
        has_dependencies: bool = False,
        affects_data: bool = False,
        expected_downtime_minutes: int = 0,
    ) -> RiskAssessment:
        """
        Calculate comprehensive risk score for a change.
        
        All input scores are 0-100 where higher = more risk.
        """
        factors: List[RiskFactor] = []
        recommendations: List[str] = []
        
        # Scope factor
        factors.append(RiskFactor(
            name="Scope",
            weight=cls.WEIGHTS["scope"],
            score=scope_score,
            description=cls._get_scope_description(scope_score),
        ))
        if scope_score > 70:
            recommendations.append("Consider breaking this change into smaller, incremental changes")
        
        # Complexity factor
        factors.append(RiskFactor(
            name="Complexity",
            weight=cls.WEIGHTS["complexity"],
            score=complexity_score,
            description=cls._get_complexity_description(complexity_score),
        ))
        if complexity_score > 70:
            recommendations.append("Ensure additional review and testing for complex changes")
        
        # Rollback capability
        rollback_score = 20 if has_rollback_plan else 80
        factors.append(RiskFactor(
            name="Rollback Capability",
            weight=cls.WEIGHTS["rollback"],
            score=rollback_score,
            description="Rollback plan documented" if has_rollback_plan else "No rollback plan",
        ))
        if not has_rollback_plan:
            recommendations.append("Document a rollback plan before proceeding")
        
        # Timing
        timing_score = 20 if is_maintenance_window else 60
        factors.append(RiskFactor(
            name="Change Window",
            weight=cls.WEIGHTS["timing"],
            score=timing_score,
            description="During maintenance window" if is_maintenance_window else "Outside maintenance window",
        ))
        if not is_maintenance_window:
            recommendations.append("Schedule change during maintenance window if possible")
        
        # Testing
        testing_score = 20 if has_testing else 70
        factors.append(RiskFactor(
            name="Testing Coverage",
            weight=cls.WEIGHTS["testing"],
            score=testing_score,
            description="Testing completed" if has_testing else "No testing documented",
        ))
        if not has_testing:
            recommendations.append("Complete testing before implementing change")
        
        # Dependencies
        dependency_score = 60 if has_dependencies else 20
        factors.append(RiskFactor(
            name="External Dependencies",
            weight=cls.WEIGHTS["dependencies"],
            score=dependency_score,
            description="Has external dependencies" if has_dependencies else "No external dependencies",
        ))
        if has_dependencies:
            recommendations.append("Coordinate with dependent systems/teams")
        
        # Data impact
        data_score = 70 if affects_data else 20
        factors.append(RiskFactor(
            name="Data Impact",
            weight=cls.WEIGHTS["data_impact"],
            score=data_score,
            description="Affects production data" if affects_data else "No data impact",
        ))
        if affects_data:
            recommendations.append("Ensure data backup before change implementation")
        
        # Downtime
        downtime_score = cls._calculate_downtime_score(expected_downtime_minutes)
        factors.append(RiskFactor(
            name="Expected Downtime",
            weight=cls.WEIGHTS["downtime"],
            score=downtime_score,
            description=f"{expected_downtime_minutes} minutes expected downtime",
        ))
        if expected_downtime_minutes > 30:
            recommendations.append("Plan for user communication about expected downtime")
        
        # Calculate weighted total
        total_weight = sum(cls.WEIGHTS.values())
        weighted_sum = sum(f.score * f.weight for f in factors)
        total_score = min(100, max(0, round(weighted_sum / total_weight)))
        
        # Determine risk level
        risk_level = cls._get_risk_level(total_score)
        
        return RiskAssessment(
            total_score=total_score,
            risk_level=risk_level,
            factors=factors,
            recommendations=recommendations,
        )
    
    @staticmethod
    def _get_risk_level(score: int) -> str:
        """Get risk level from score."""
        if score >= 80:
            return "CRITICAL"
        elif score >= 60:
            return "HIGH"
        elif score >= 40:
            return "MEDIUM"
        elif score >= 20:
            return "LOW"
        return "MINIMAL"
    
    @staticmethod
    def _get_scope_description(score: int) -> str:
        """Get scope description from score."""
        if score >= 80:
            return "Enterprise-wide impact"
        elif score >= 60:
            return "Multiple systems affected"
        elif score >= 40:
            return "Single system with dependencies"
        elif score >= 20:
            return "Isolated system"
        return "Minimal scope"
    
    @staticmethod
    def _get_complexity_description(score: int) -> str:
        """Get complexity description from score."""
        if score >= 80:
            return "Highly complex - multiple components"
        elif score >= 60:
            return "Complex - significant changes"
        elif score >= 40:
            return "Moderate complexity"
        elif score >= 20:
            return "Low complexity"
        return "Trivial change"
    
    @staticmethod
    def _calculate_downtime_score(minutes: int) -> int:
        """Calculate downtime risk score."""
        if minutes == 0:
            return 10
        elif minutes <= 5:
            return 20
        elif minutes <= 15:
            return 40
        elif minutes <= 30:
            return 60
        elif minutes <= 60:
            return 75
        return 90
    
    @classmethod
    def get_risk_explanation(cls, risk_level: str) -> str:
        """Get human-readable explanation for risk level."""
        explanations = {
            "MINIMAL": "This change has very low risk and can proceed with standard approval.",
            "LOW": "This change has low risk. Standard review process is sufficient.",
            "MEDIUM": "This change has moderate risk. Ensure all documentation is complete and consider additional review.",
            "HIGH": "This change has high risk. Requires thorough review, testing, and CAB approval.",
            "CRITICAL": "This change has critical risk. Requires executive approval and comprehensive risk mitigation.",
        }
        return explanations.get(risk_level, "Unknown risk level")
