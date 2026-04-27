import React, { useState, useEffect } from 'react';
import './App.css';
import AIAssistant from './AIAssistant';
import IncidentForm from './components/IncidentForm';
import AIAnalysisPreview from './components/AIAnalysisPreview';
import IncidentList from './components/IncidentList';

function App() {
  const [incidents, setIncidents] = useState([]);
  const [aiAnalysis, setAiAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showAnalysis, setShowAnalysis] = useState(false);
  const [apiStatus, setApiStatus] = useState('Checking...');
  const [aiEndpointStatus, setAiEndpointStatus] = useState('Not tested');

  // Use environment variable with fallback
  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
  const API_URL = `${API_BASE_URL}/api/v1`;

  // Helper function to transform API data to match frontend structure
  const transformIncidentData = (apiData) => {
    console.log('API data structure:', apiData);

    let incidentsArray = [];

    // Case 1: API returns {incidents: [...], count: X}
    if (apiData && Array.isArray(apiData.incidents)) {
      incidentsArray = apiData.incidents;
    }
    // Case 2: API returns {incident: {...}, ai_analysis: {...}, message: "..."}
    else if (apiData && apiData.incident) {
      incidentsArray = [apiData.incident];
    }
    // Case 3: API returns an array directly
    else if (Array.isArray(apiData)) {
      incidentsArray = apiData;
    }
    // Case 4: API returns a single incident object
    else if (apiData && typeof apiData === 'object') {
      incidentsArray = [apiData];
    }

    return incidentsArray.map(item => {
      const aiAnalysisData = item.ai_analysis || item.analysis || {};

      // Determine severity/priority
      let severity = 'P3';
      const rawSeverity = item.priority || item.severity || aiAnalysisData.ai_severity;
      if (rawSeverity) {
        const severityMap = {
          'High': 'P1', 'Medium': 'P2', 'Low': 'P3',
          'Critical': 'P1', 'Major': 'P2', 'Minor': 'P3',
          'Info': 'P4', 'Urgent': 'P1', 'Normal': 'P3'
        };
        severity = severityMap[rawSeverity] || rawSeverity;
      }

      let incidentId = item.id || item.incident_id || `INC-${new Date().getTime()}`;

      return {
        incident_id: incidentId,
        title: item.title || 'Untitled',
        description: item.description || '',
        status: item.status || 'reported',
        severity: severity,
        created_at: item.created_at || item.createdAt || item.timestamp || new Date().toISOString(),
        ai_category: item.ai_category || item.category || item.type || aiAnalysisData.ai_category || 'Uncategorized',
        ai_priority_score: item.ai_priority_score || item.priority_score || aiAnalysisData.ai_priority_score || 50,
        ai_confidence: aiAnalysisData.ai_confidence || 0.85,
        ai_suggested_solutions: aiAnalysisData.ai_suggested_solutions || [],
        service_impacted: item.service_impacted || '',
        affected_users: item.affected_users || 0,
        _raw: item,
        _ai_analysis: aiAnalysisData
      };
    });
  };

  useEffect(() => {
    fetchIncidents();
    checkApiHealth();
    testAiEndpoint();
  }, []);

  const checkApiHealth = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/health`);
      if (response.ok) {
        setApiStatus('✅ Connected');
      } else {
        setApiStatus('⚠️ API Error');
      }
    } catch (error) {
      setApiStatus('❌ Cannot connect');
    }
  };

  const testAiEndpoint = async () => {
    try {
      setAiEndpointStatus('Testing...');
      const response = await fetch(`${API_URL}/ai/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: 'Test Database Outage',
          description: 'Database server is down affecting all users',
          service_impacted: 'Database',
          affected_users: 1000
        })
      });

      if (response.ok) {
        const data = await response.json();
        setAiEndpointStatus('✅ Working');
        return data;
      } else {
        setAiEndpointStatus('❌ Failed');
        return null;
      }
    } catch (error) {
      setAiEndpointStatus('❌ Cannot connect');
      return null;
    }
  };

  const fetchIncidents = async () => {
    try {
      const response = await fetch(`${API_URL}/incidents/`);
      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

      const rawData = await response.json();
      const transformedData = transformIncidentData(rawData);
      setIncidents(transformedData);
    } catch (error) {
      console.error('Error fetching incidents:', error);
      setIncidents([]);
    }
  };

  const handleIncidentSubmit = async (formData, resetCallback) => {
    setLoading(true);

    try {
      // 1. Get AI analysis preview
      const analysisResponse = await fetch(`${API_URL}/ai/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: formData.title,
          description: formData.description,
          service_impacted: formData.service_impacted || null,
          affected_users: formData.affected_users ? parseInt(formData.affected_users) : null
        })
      });

      if (!analysisResponse.ok) throw new Error(`AI analysis failed: ${analysisResponse.status}`);

      const analysis = await analysisResponse.json();
      const aiData = analysis.analysis || analysis;

      setAiAnalysis({ analysis: aiData });
      setShowAnalysis(true);

      const hasRealAiData = aiData.ai_category && aiData.ai_category !== 'Uncategorized';

      // 2. Create incident
      const incidentData = {
        title: formData.title,
        description: formData.description,
        service_impacted: formData.service_impacted || null,
        affected_users: formData.affected_users ? parseInt(formData.affected_users) : null,
        source: 'manual',
        ...(hasRealAiData && {
          ai_category: aiData.ai_category,
          ai_severity: aiData.ai_severity,
          ai_priority_score: aiData.ai_priority_score,
          ai_confidence: aiData.ai_confidence,
          ai_suggested_solutions: aiData.ai_suggested_solutions
        })
      };

      const incidentResponse = await fetch(`${API_URL}/incidents/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(incidentData)
      });

      if (!incidentResponse.ok) throw new Error(`Incident creation failed: ${incidentResponse.status}`);

      const createdIncident = await incidentResponse.json();

      // Handle response structure
      let incidentToAdd = createdIncident;
      if (createdIncident.incident) {
        incidentToAdd = createdIncident.incident;
      }

      // Merge AI data if backend didn't return it
      if (hasRealAiData && !incidentToAdd.ai_analysis) {
        incidentToAdd.ai_analysis = aiData;
        incidentToAdd.ai_category = aiData.ai_category;
        incidentToAdd.ai_severity = aiData.ai_severity;
        incidentToAdd.ai_priority_score = aiData.ai_priority_score;
        incidentToAdd.ai_confidence = aiData.ai_confidence;
        incidentToAdd.ai_suggested_solutions = aiData.ai_suggested_solutions;
      }

      const transformedIncident = transformIncidentData(incidentToAdd);
      setIncidents(prev => [transformedIncident[0], ...prev]);

      resetCallback();

      setTimeout(() => {
        setShowAnalysis(false);
        setAiAnalysis(null);
      }, 5000);

      alert(`✅ Incident created successfully!${hasRealAiData ? ' AI analysis applied.' : ' Using default values.'}`);

    } catch (error) {
      console.error('Error creating incident:', error);
      alert(`❌ Failed to create incident: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <header className="header">
        <h1>🤖 AI Incident Management System</h1>
        <p>AI-powered incident classification, prioritization and resolution</p>
        <div className="system-status">
          <span className="status-indicator active"></span>
          <span>Backend: {API_BASE_URL}</span>
          <span style={{ marginLeft: '20px', fontSize: '14px' }}>Status: {apiStatus}</span>
          <span style={{ marginLeft: '20px', fontSize: '14px' }}>AI Endpoint: {aiEndpointStatus}</span>
        </div>
      </header>

      <div className="dashboard">
        <IncidentForm
          onSubmit={handleIncidentSubmit}
          isLoading={loading}
          aiEndpointStatus={aiEndpointStatus}
          onTestAiEndpoint={testAiEndpoint}
        />

        {showAnalysis && (
          <AIAnalysisPreview
            analysis={aiAnalysis}
            onClose={() => setShowAnalysis(false)}
          />
        )}
      </div>

      <IncidentList
        incidents={incidents}
        isLoading={loading}
        onRefresh={fetchIncidents}
        apiUrl={API_URL}
      />

      <AIAssistant apiUrl={API_URL} />

      <footer className="footer">
        <p>AI Incident Management System © Demo for Team Presentation • Backend API: <a href={`${API_BASE_URL}/docs`} target="_blank" rel="noreferrer">OpenAPI Docs</a></p>
        <p style={{ fontSize: '12px', marginTop: '5px' }}>
          Frontend: localhost:3000 | Backend: {API_BASE_URL} | AI Status: {aiEndpointStatus}
        </p>
        <div style={{ fontSize: '11px', color: '#666', marginTop: '5px' }}>
          <strong>Note:</strong> To see actual AI analysis, the backend needs to:
          <ul style={{ margin: '5px 0', paddingLeft: '20px' }}>
            <li>Return AI fields (ai_category, ai_severity, ai_priority_score) in incident responses</li>
            <li>Store AI analysis when creating incidents</li>
            <li>Have a working AI analysis endpoint at {API_URL}/ai/analyze</li>
          </ul>
        </div>
      </footer>
    </div>
  );
}

export default App;