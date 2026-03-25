import React, { useState } from 'react';

const IncidentForm = ({ onSubmit, isLoading, aiEndpointStatus, onTestAiEndpoint }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    service_impacted: '',
    affected_users: ''
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData, () => {
      // Reset form callback
      setFormData({
        title: '',
        description: '',
        service_impacted: '',
        affected_users: ''
      });
    });
  };

  return (
    <div className="card">
      <h2>📝 Report New Incident</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="title">Title *</label>
          <input
            id="title"
            type="text"
            name="title"
            value={formData.title}
            onChange={handleChange}
            placeholder="Brief incident title"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="description">Description *</label>
          <textarea
            id="description"
            name="description"
            value={formData.description}
            onChange={handleChange}
            placeholder="Detailed incident description..."
            rows="4"
            required
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="service_impacted">Service Impacted</label>
            <input
              id="service_impacted"
              type="text"
              name="service_impacted"
              value={formData.service_impacted}
              onChange={handleChange}
              placeholder="e.g., Payment API, Database"
            />
          </div>

          <div className="form-group">
            <label htmlFor="affected_users">Affected Users</label>
            <input
              id="affected_users"
              type="number"
              name="affected_users"
              value={formData.affected_users}
              onChange={handleChange}
              placeholder="Estimated number"
              min="0"
            />
          </div>
        </div>

        <button type="submit" className="submit-btn" disabled={isLoading}>
          {isLoading ? '🤖 AI Processing...' : 'Submit Incident with AI Analysis'}
        </button>

        <div style={{ marginTop: '10px', fontSize: '12px', color: '#666' }}>
          <small>AI Endpoint Status: {aiEndpointStatus}</small>
          {aiEndpointStatus !== '✅ Working' && (
            <button
              type="button"
              onClick={onTestAiEndpoint}
              style={{ marginLeft: '10px', padding: '2px 5px', fontSize: '10px' }}
            >
              Test AI Endpoint
            </button>
          )}
        </div>
      </form>
    </div>
  );
};

export default IncidentForm;
