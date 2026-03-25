# app/models/incident.py
from sqlalchemy import Column, Integer, String, DateTime, Text, Enum, Boolean, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import enum
import json
from datetime import datetime

Base = declarative_base()

class IncidentStatus(str, enum.Enum):
    REPORTED = "reported"
    TRIAGED = "triaged"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    CLOSED = "closed"
    OPEN = "open"  # Legacy support

class IncidentSeverity(str, enum.Enum):
    P1 = "P1"  # Critical
    P2 = "P2"  # High
    P3 = "P3"  # Medium
    P4 = "P4"  # Low
    CRITICAL = "Critical"  # Legacy support
    HIGH = "High"          # Legacy support
    MEDIUM = "Medium"      # Legacy support
    LOW = "Low"            # Legacy support

class IncidentSource(str, enum.Enum):
    MANUAL = "manual"
    MONITORING = "monitoring"
    CUSTOMER = "customer"
    SYSTEM = "system"
    EXTERNAL = "external"

class Incident(Base):
    __tablename__ = "incidents"
    
    # Core fields
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(String, unique=True, index=True)  # Format: INC-2024-001 or legacy INC- timestamp
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    
    # Status and priority (supporting both old and new)
    status = Column(Enum(IncidentStatus), default=IncidentStatus.REPORTED)
    priority = Column(String(20))  # Legacy field - will be migrated to severity
    severity = Column(Enum(IncidentSeverity), default=IncidentSeverity.P3)
    
    # Source
    source = Column(Enum(IncidentSource), default=IncidentSource.MANUAL)
    
    # AI Analysis Fields (with defaults for consistency)
    ai_confidence = Column(Float, default=0.85)
    ai_category = Column(String(100), default='Uncategorized')  # e.g., "network", "database", "application"
    ai_tags = Column(JSON, default=lambda: [])  # List of tags
    ai_similar_incidents = Column(JSON, default=lambda: [])  # Similar past incidents
    ai_suggested_solutions = Column(JSON, default=lambda: [])  # Suggested fixes
    ai_priority_score = Column(Float, default=50.0)  # 0-100 priority score
    ai_severity = Column(String(20))  # Legacy field - will be mapped to severity
    
    # Store complete AI analysis as JSON for backward compatibility
    ai_analysis = Column(Text, default='{}')  # JSON string
    
    # Assignment
    assigned_to = Column(String)
    assigned_team = Column(String)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    resolved_at = Column(DateTime)
    
    # Metadata and impact assessment
    service_impacted = Column(String(100), default='')
    affected_users = Column(Integer, default=0)
    business_impact = Column(String)
    
    # Legacy fields for backward compatibility
    _raw = Column(Text, default='{}')  # JSON string for raw API data
    _ai_analysis_data = Column(Text, default='{}')  # JSON string for AI analysis data
    
    def __init__(self, **kwargs):
        # Generate incident_id if not provided
        if 'incident_id' not in kwargs or not kwargs['incident_id']:
            kwargs['incident_id'] = f"INC-{int(datetime.now().timestamp() * 1000)}"
        
        # Map legacy priority to severity if needed
        if 'priority' in kwargs and kwargs['priority'] and 'severity' not in kwargs:
            priority_map = {
                'High': IncidentSeverity.P1,
                'Critical': IncidentSeverity.P1,
                'Urgent': IncidentSeverity.P1,
                'Medium': IncidentSeverity.P3,
                'Major': IncidentSeverity.P2,
                'Low': IncidentSeverity.P4,
                'Minor': IncidentSeverity.P3,
                'Normal': IncidentSeverity.P3,
                'Info': IncidentSeverity.P4
            }
            if kwargs['priority'] in priority_map:
                kwargs['severity'] = priority_map[kwargs['priority']]
        
        # Map legacy ai_severity to severity if needed
        if 'ai_severity' in kwargs and kwargs['ai_severity'] and 'severity' not in kwargs:
            ai_severity_map = {
                'P1': IncidentSeverity.P1,
                'P2': IncidentSeverity.P2,
                'P3': IncidentSeverity.P3,
                'P4': IncidentSeverity.P4,
                'Critical': IncidentSeverity.P1,
                'High': IncidentSeverity.P2,
                'Medium': IncidentSeverity.P3,
                'Low': IncidentSeverity.P4
            }
            if kwargs['ai_severity'] in ai_severity_map:
                kwargs['severity'] = ai_severity_map[kwargs['ai_severity']]
        
        # Ensure AI fields have defaults
        ai_defaults = {
            'ai_confidence': 0.85,
            'ai_category': 'Uncategorized',
            'ai_tags': [],
            'ai_similar_incidents': [],
            'ai_suggested_solutions': [],
            'ai_priority_score': 50.0,
            'ai_analysis': '{}',
            '_raw': '{}',
            '_ai_analysis_data': '{}'
        }
        
        for field, default in ai_defaults.items():
            if field not in kwargs or kwargs[field] is None:
                kwargs[field] = default
        
        # Convert dict/list to JSON strings for storage
        if 'ai_analysis' in kwargs and isinstance(kwargs['ai_analysis'], dict):
            kwargs['ai_analysis'] = json.dumps(kwargs['ai_analysis'])
        
        if '_raw' in kwargs and isinstance(kwargs['_raw'], dict):
            kwargs['_raw'] = json.dumps(kwargs['_raw'])
        
        if '_ai_analysis_data' in kwargs and isinstance(kwargs['_ai_analysis_data'], dict):
            kwargs['_ai_analysis_data'] = json.dumps(kwargs['_ai_analysis_data'])
        
        super().__init__(**kwargs)
    
    def to_dict(self):
        """Convert incident to dictionary with consistent structure"""
        # Parse JSON fields
        try:
            ai_analysis = json.loads(self.ai_analysis) if self.ai_analysis else {}
        except:
            ai_analysis = {}
        
        try:
            ai_tags = self.ai_tags if self.ai_tags else []
        except:
            ai_tags = []
        
        try:
            ai_similar_incidents = self.ai_similar_incidents if self.ai_similar_incidents else []
        except:
            ai_similar_incidents = []
        
        try:
            ai_suggested_solutions = self.ai_suggested_solutions if self.ai_suggested_solutions else []
        except:
            ai_suggested_solutions = []
        
        try:
            _raw = json.loads(self._raw) if self._raw else {}
        except:
            _raw = {}
        
        try:
            _ai_analysis_data = json.loads(self._ai_analysis_data) if self._ai_analysis_data else {}
        except:
            _ai_analysis_data = {}
        
        # Build the response
        result = {
            # Core fields
            'id': self.id,
            'incident_id': self.incident_id or f"INC-{self.id}",
            'title': self.title,
            'description': self.description,
            
            # Status and priority
            'status': self.status.value if hasattr(self.status, 'value') else str(self.status),
            'priority': self.priority,  # Legacy field
            'severity': self.severity.value if hasattr(self.severity, 'value') else str(self.severity),
            
            # Source
            'source': self.source.value if hasattr(self.source, 'value') else str(self.source),
            
            # AI Analysis Fields
            'ai_confidence': float(self.ai_confidence) if self.ai_confidence is not None else 0.85,
            'ai_category': self.ai_category or 'Uncategorized',
            'ai_tags': ai_tags,
            'ai_similar_incidents': ai_similar_incidents,
            'ai_suggested_solutions': ai_suggested_solutions,
            'ai_priority_score': float(self.ai_priority_score) if self.ai_priority_score is not None else 50.0,
            'ai_severity': self.ai_severity,  # Legacy field
            
            # Complete AI analysis (backward compatibility)
            'ai_analysis': ai_analysis if ai_analysis else {
                'ai_category': self.ai_category or 'Uncategorized',
                'ai_severity': self.ai_severity or (self.severity.value if hasattr(self.severity, 'value') else str(self.severity)),
                'ai_priority_score': float(self.ai_priority_score) if self.ai_priority_score is not None else 50.0,
                'ai_confidence': float(self.ai_confidence) if self.ai_confidence is not None else 0.85,
                'ai_suggested_solutions': ai_suggested_solutions,
                'source': self.source.value if hasattr(self.source, 'value') else str(self.source),
                'ai_tags': ai_tags,
                'ai_similar_incidents': ai_similar_incidents
            },
            
            # Assignment
            'assigned_to': self.assigned_to,
            'assigned_team': self.assigned_team,
            
            # Timestamps
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            
            # Metadata
            'service_impacted': self.service_impacted or '',
            'affected_users': self.affected_users or 0,
            'business_impact': self.business_impact,
            
            # Debug fields (for frontend compatibility)
            '_raw': _raw,
            '_ai_analysis': _ai_analysis_data,
            '_transformed_at': datetime.now().isoformat()
        }
        
        return result
    
    def get_severity_for_display(self):
        """Get formatted severity for display"""
        severity_map = {
            'P1': 'P1 (Critical)',
            'P2': 'P2 (High)',
            'P3': 'P3 (Medium)',
            'P4': 'P4 (Low)',
            'Critical': 'P1 (Critical)',
            'High': 'P2 (High)',
            'Medium': 'P3 (Medium)',
            'Low': 'P4 (Low)'
        }
        
        severity_str = self.severity.value if hasattr(self.severity, 'value') else str(self.severity)
        return severity_map.get(severity_str, severity_str)
    
    def get_status_icon(self):
        """Get emoji icon for status"""
        status_icons = {
            'reported': '🚨',
            'open': '🚨',
            'triaged': '📋',
            'investigating': '🔍',
            'resolved': '✅',
            'closed': '📁'
        }
        
        status_str = self.status.value if hasattr(self.status, 'value') else str(self.status)
        return status_icons.get(status_str, '❓')
    
    @classmethod
    def from_api_data(cls, api_data):
        """Create incident from API data with proper mapping"""
        # Extract AI analysis from various possible locations
        ai_analysis = api_data.get('ai_analysis') or {}
        if isinstance(ai_analysis, str):
            try:
                ai_analysis = json.loads(ai_analysis)
            except:
                ai_analysis = {}
        
        # Map API fields to model fields
        mapped_data = {
            'id': api_data.get('id'),
            'incident_id': api_data.get('incident_id') or api_data.get('id'),
            'title': api_data.get('title', 'Untitled'),
            'description': api_data.get('description', ''),
            
            # Map status
            'status': api_data.get('status', 'reported'),
            
            # Map severity from multiple possible fields
            'priority': api_data.get('priority'),
            'ai_severity': api_data.get('ai_severity'),
            'severity': api_data.get('severity') or 
                       api_data.get('ai_severity') or 
                       ('P1' if api_data.get('priority') == 'High' else 'P3'),
            
            # Map source
            'source': api_data.get('source', 'manual'),
            
            # AI fields
            'ai_confidence': api_data.get('ai_confidence') or ai_analysis.get('ai_confidence', 0.85),
            'ai_category': api_data.get('ai_category') or ai_analysis.get('ai_category', 'Uncategorized'),
            'ai_priority_score': api_data.get('ai_priority_score') or ai_analysis.get('ai_priority_score', 50.0),
            'ai_suggested_solutions': api_data.get('ai_suggested_solutions') or ai_analysis.get('ai_suggested_solutions', []),
            
            # Additional fields
            'service_impacted': api_data.get('service_impacted', ''),
            'affected_users': api_data.get('affected_users', 0),
            
            # Store raw data for debugging
            '_raw': api_data,
            '_ai_analysis_data': ai_analysis
        }
        
        # Handle ai_tags and ai_similar_incidents
        if 'ai_tags' in api_data:
            mapped_data['ai_tags'] = api_data['ai_tags']
        elif 'ai_tags' in ai_analysis:
            mapped_data['ai_tags'] = ai_analysis['ai_tags']
        
        if 'ai_similar_incidents' in api_data:
            mapped_data['ai_similar_incidents'] = api_data['ai_similar_incidents']
        elif 'ai_similar_incidents' in ai_analysis:
            mapped_data['ai_similar_incidents'] = ai_analysis['ai_similar_incidents']
        
        return cls(**mapped_data)