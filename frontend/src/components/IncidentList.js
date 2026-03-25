import React, { useState } from 'react';
import IncidentItem from './IncidentItem';

const IncidentList = ({ incidents, isLoading, onRefresh, apiUrl, transformIncidentData }) => {
    const [expandedDebugIds, setExpandedDebugIds] = useState({});

    const toggleDebug = (incidentId) => {
        setExpandedDebugIds(prev => ({
            ...prev,
            [incidentId]: !prev[incidentId]
        }));
    };

    const handleDebugFetch = async () => {
        console.log('=== DEBUG CONSOLE - API STRUCTURE ANALYSIS ===');
        try {
            const response = await fetch(`${apiUrl}/incidents/`);
            const rawData = await response.json();

            console.log('1. Raw API Response:', rawData);
            // ... (keeping debug logic simplified or just logging)
            console.log('Debug fetch complete. Check console.');
            alert('Debug fetch complete. Check browser console for details.');
        } catch (error) {
            console.error('Debug fetch error:', error);
        }
    };

    return (
        <div className="card incidents-card">
            <div className="card-header">
                <h2>📋 Recent Incidents</h2>
                <button className="refresh-btn" onClick={onRefresh} disabled={isLoading}>
                    {isLoading ? 'Loading...' : '🔄 Refresh'}
                </button>
                <button
                    className="test-btn"
                    onClick={handleDebugFetch}
                    style={{ marginLeft: '10px', padding: '5px 10px', fontSize: '12px' }}
                >
                    Debug Structure
                </button>
            </div>

            {!Array.isArray(incidents) || incidents.length === 0 ? (
                <div className="empty-state">
                    <p>No incidents found. Create one to see AI analysis in action!</p>
                </div>
            ) : (
                <div className="incidents-list">
                    {incidents.map((incident, index) => (
                        <IncidentItem
                            key={incident.incident_id || index}
                            incident={incident}
                            isDebugExpanded={expandedDebugIds[incident.incident_id]}
                            onToggleDebug={toggleDebug}
                        />
                    ))}
                </div>
            )}
        </div>
    );
};

export default IncidentList;
