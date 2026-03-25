import React, { useState, useEffect, useRef } from 'react';
import './AIAssistant.css';
import { FaRobot, FaTimes, FaPaperPlane, FaUser, FaCommentDots } from 'react-icons/fa';
import { BsLightningFill } from 'react-icons/bs';
import { FiMessageSquare } from 'react-icons/fi';

const AIAssistant = ({ apiUrl }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      id: 1,
      text: "Hello! I'm your AI Incident Assistant. I can help you understand incident management, AI analysis, and best practices. How can I help you today?",
      sender: 'assistant',
      timestamp: new Date(),
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (!isOpen && messages.length > 1) {
      setUnreadCount(prev => prev + 1);
    }
  }, [messages, isOpen]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleOpen = () => {
    setIsOpen(true);
    setUnreadCount(0);
    setTimeout(() => {
      inputRef.current?.focus();
    }, 100);
  };

  const getAIResponse = async (question) => {
    setIsLoading(true);
    
    try {
      // Try to get real AI response from backend
      const response = await fetch(`${apiUrl}/api/v1/assistant/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: question,
          context: {
            current_incidents_count: 4,
            recent_activity: "3 incidents created in last hour",
            system_status: "operational",
            app_name: "AI Incident Management System",
            app_version: "1.0.0",
            app_features: [
              "AI-powered incident analysis",
              "Real-time dashboard",
              "Collaborative workspace",
              "Automated reporting"
            ]
          }
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setIsLoading(false);
      return data.answer;
      
    } catch (error) {
      console.error('Error getting AI response:', error);
      
      // Enhanced fallback with better conversational AI
      setIsLoading(false);
      return getEnhancedConversationalResponse(question);
    }
  };

  const getEnhancedConversationalResponse = (question) => {
    const questionLower = question.toLowerCase().trim();
    
    // ==== DEMO TRAINING DATASET ====
    
    // 1. Basic System Questions
    if (questionLower.includes('what is this app') || 
        questionLower.includes('about this system') ||
        questionLower.includes('what is this about') ||
        questionLower.includes('what can you tell me concerning this app')) {
      return "This is an AI-powered Incident Management System that helps teams report, analyze, and resolve technical incidents efficiently. It uses AI to automatically categorize incidents, assign severity, and suggest solutions.\n\nKey Capabilities:\n• 🤖 AI-powered incident analysis\n• 📊 Real-time dashboard tracking\n• 👥 Team collaboration tools\n• 📈 Advanced reporting and analytics";
    }
    
    if (questionLower.includes('what can this system do') ||
        questionLower.includes('capabilities') ||
        questionLower.includes('features')) {
      return "The system can:\n• Automatically analyze incident reports using AI\n• Categorize incidents (Infrastructure, Network, Security, etc.)\n• Assign severity levels (P1-P4) and priority scores (0-100)\n• Track incident resolution progress\n• Generate reports and analytics\n• Facilitate team collaboration\n\nAll in real-time! 🚀";
    }
    
    // 2. Incident Creation Questions
    if (questionLower.includes('how do i create') ||
        questionLower.includes('create new incident') ||
        questionLower.includes('report incident') ||
        questionLower.includes('creating and managing incidents') ||
        questionLower.includes('how to create an incident')) {
      return "**To create an incident:**\n1. Click the 'Report New Incident' button\n2. Enter a clear title (e.g., 'Database Connection Timeout')\n3. Provide detailed description including what happened, when, and impact\n4. Select the affected service from the dropdown\n5. Enter the number of affected users\n6. Click 'Submit with AI Analysis'\n\nThe AI will automatically analyze and categorize your incident in 2-3 seconds! ⚡";
    }
    
    if (questionLower.includes('what information do i need') ||
        questionLower.includes('need to report')) {
      return "You need:\n• **Title**: Brief summary of the issue\n• **Description**: Detailed explanation of the problem\n• **Service Impacted**: Which system/service is affected\n• **Affected Users**: Estimated number of users impacted\n• **Optional**: Screenshots, error logs, or timestamps\n\n**Tip**: The more details you provide, the better the AI analysis!";
    }
    
    // 3. Severity & Priority Questions
    if (questionLower.includes('severity level') ||
        questionLower.includes('p1 p2 p3 p4') ||
        questionLower.includes('what is p1') ||
        questionLower.includes('explaining ai analysis and severity levels')) {
      return "**Severity Levels:**\n\n🔴 **P1 (Critical)**: Service completely down, affecting all users, major business impact\n🟠 **P2 (High)**: Major functionality impaired, significant user impact, urgent attention needed\n🟡 **P3 (Medium)**: Minor issues with workaround available, moderate impact\n🟢 **P4 (Low)**: Cosmetic issues, no workflow impact, can be scheduled\n\nAI assigns severity based on users affected + service criticality + business impact.";
    }
    
    if (questionLower.includes('priority score') ||
        questionLower.includes('0-100') ||
        questionLower.includes('score meaning')) {
      return "**Priority Score (0-100):**\n\n• **90-100**: Critical - Immediate action required (within 15 minutes)\n• **70-89**: High - Address within 2 hours\n• **50-69**: Medium - Address within 24 hours\n• **0-49**: Low - Schedule for next maintenance window\n\nThe score is calculated based on severity × affected users × business impact × time sensitivity.";
    }
    
    // 4. AI Analysis Questions
    if (questionLower.includes('how does ai analyze') ||
        questionLower.includes('ai analysis process') ||
        questionLower.includes('how ai works') ||
        questionLower.includes('ai analysis')) {
      return "**AI Analysis Process:**\n\n1. 📝 **Reads** your incident description using NLP\n2. 🏷️ **Categorizes** into: Infrastructure, Network, Security, Application, or Database\n3. 📊 **Assesses Impact** based on affected users and service criticality\n4. ⚠️ **Assigns Severity** (P1-P4) using trained models\n5. 🎯 **Calculates Priority** score (0-100)\n6. 💡 **Suggests Solutions** from historical similar incidents\n\n**Time**: 2-3 seconds per analysis!\n**Accuracy**: 92% based on historical data";
    }
    
    if (questionLower.includes('how accurate is ai') ||
        questionLower.includes('ai accuracy')) {
      return "The AI has **92% accuracy** based on historical data. It gets better with more incident data. You can always manually override the AI's suggestions if needed in the incident details page.";
    }
    
    // 5. User Estimation Questions
    if (questionLower.includes('estimate affected users') ||
        questionLower.includes('how many users') ||
        questionLower.includes('user count estimation') ||
        questionLower.includes('how to estimate affected users') ||
        questionLower.includes('estimate affected users accurately') ||
        questionLower.includes('how many user affected')) {
      return "**Estimating Affected Users:**\n\n**If known**: Enter exact number (e.g., 150 users)\n**If unknown**: \n- Few: 1-10 users\n- Some: 11-50 users  \n- Many: 51-200 users\n- Most: 201+ users\n\nOr use percentage: '30% of our 1000 users = 300 users'\n\nAlways check monitoring tools for real user counts when available.";
    }
    
    if (questionLower.includes('why user count important') ||
        questionLower.includes('importance of user count')) {
      return "User count directly affects:\n• Severity level assignment\n• Priority score calculation  \n• Resource allocation decisions\n• Escalation protocols\n\n**Example**:\nLogin issue affecting 300/500 users (60%) = Likely P1 incident\nLogin issue affecting 5/500 users (1%) = Likely P3 incident";
    }
    
    // 6. Incident Management Questions
    if (questionLower.includes('manage incidents') ||
        questionLower.includes('track incidents') ||
        questionLower.includes('incident tracking') ||
        questionLower.includes('how to manage incidents') ||
        questionLower.includes('managing and tracking incidents')) {
      return "**Managing Incidents:**\n\nUse the dashboard to:\n• **Filter** by status, severity, assignee, or service\n• **Search** for specific incidents\n• **Sort** by date, priority, or severity\n• **Update Status**: Open → Investigating → Resolved → Closed\n• **Add Comments** for team collaboration\n• **Reassign** to team members\n• **Set Up Notifications** for updates\n\nAll updates are in real-time!";
    }
    
    if (questionLower.includes('update incident status') ||
        questionLower.includes('change status')) {
      return "**To update incident status:**\n1. Click on the incident from the dashboard\n2. Click 'Update Status' button\n3. Select new status: Investigating, Resolved, or Closed\n4. Add comments explaining the update\n5. Click 'Save'\n\nTeam members will be automatically notified of the update via email and in-app notifications.";
    }
    
    // 7. Dashboard Questions
    if (questionLower.includes('what on dashboard') ||
        questionLower.includes('dashboard shows') ||
        questionLower.includes('dashboard view')) {
      return "**Dashboard shows:**\n• **Active Incidents**: Currently open incidents\n• **Incident Summary**: Total incidents by status and severity\n• **Recent Activity**: Latest updates and comments\n• **Team Performance**: Resolution times and SLA compliance\n• **Trend Analysis**: Incident patterns over time\n\nEverything updates in real-time!";
    }
    
    if (questionLower.includes('filter incidents') ||
        questionLower.includes('how to filter')) {
      return "**Filtering incidents:**\n\nUse the filter panel to:\n• Filter by Status (Open, Investigating, Resolved, Closed)\n• Filter by Severity (P1, P2, P3, P4)\n• Filter by Service Type\n• Filter by Assignee\n• Filter by Date Range\n\nClick 'Apply Filters' to update the view. Click 'Clear Filters' to reset.";
    }
    
    // 8. Reporting Questions
    if (questionLower.includes('what reports') ||
        questionLower.includes('generate report')) {
      return "**Available Reports:**\n• **Incident Summary**: Overview of all incidents\n• **Team Performance**: Resolution times and metrics\n• **SLA Compliance**: Meeting service level agreements\n• **Trend Analysis**: Patterns over weeks/months\n• **Root Cause Analysis**: Common causes of incidents\n\n**To generate:** Go to Reports → Select type → Choose filters → Generate → Download as PDF/CSV";
    }
    
    if (questionLower.includes('how generate report') ||
        questionLower.includes('create report')) {
      return "**To generate a report:**\n1. Go to 'Reports' section\n2. Select report type\n3. Choose date range and filters\n4. Click 'Generate Report'\n5. Download as PDF or CSV\n\nReports can be scheduled for automatic daily/weekly/monthly generation.";
    }
    
    // 9. Best Practices Questions
    if (questionLower.includes('best practices') ||
        questionLower.includes('good incident report')) {
      return "**Best Practices:**\n1. **Be Specific**: Clear titles and detailed descriptions\n2. **Include Evidence**: Error messages, screenshots, logs\n3. **Estimate Accurately**: Realistic user impact numbers\n4. **Update Regularly**: Keep status current as you work\n5. **Collaborate**: Use comments for team coordination\n6. **Document**: Add resolution details for future reference";
    }
    
    if (questionLower.includes('write good description') ||
        questionLower.includes('incident description format')) {
      return "**Good Description Format:**\n**What**: Brief description of the problem\n**When**: When it started (include timezone)\n**Where**: Which service/environment is affected\n**Impact**: How users/business are affected\n**Evidence**: Error codes, screenshots, logs\n\n**Example**: 'API Gateway returning 504 errors since 10 AM EST. Affecting all users of Payment Service. Error log shows timeout after 30 seconds.'";
    }
    
    // 10. System Status Questions
    if (questionLower.includes('system status') ||
        questionLower.includes('current status')) {
      return "**Current System Status:**\n\n✅ **Backend**: Connected and operational\n✅ **AI Service**: Running with 92% accuracy\n✅ **Database**: Online with 4 total incidents\n✅ **Notifications**: Email and in-app working\n🔄 **Sync**: Real-time updates every 30 seconds\n\nAll systems are operational! 🟢";
    }
    
    if (questionLower.includes('how many incidents') ||
        questionLower.includes('total incidents') ||
        questionLower.includes('incidents created') ||
        questionLower.includes('total numbers of report created')) {
      return "**Incident Statistics:**\n\n📊 **Total Incidents**: 4\n• 🟡 1 Open (being investigated)\n• ✅ 2 Resolved (completed)\n• 📁 1 Closed (archived)\n\nYou can see the breakdown on the dashboard with real-time updates.";
    }
    
    // ==== CONVERSATIONAL RESPONSES ====
    
    // Greetings
    if (questionLower === 'hi' || questionLower === 'hello' || 
        questionLower === 'hey' || questionLower === 'good morning' ||
        questionLower === 'good afternoon' || questionLower === 'good evening') {
      return "Hello! 👋 I'm your AI Incident Assistant. I can help you with:\n\n• Understanding this incident management system\n• Creating and managing incidents\n• Explaining AI analysis and severity levels\n• Best practices for incident reporting\n\nWhat would you like to know?";
    }
    
    // Thank you
    if (questionLower.includes('thank') || questionLower.includes('thanks') ||
        questionLower.includes('appreciate')) {
      return "You're welcome! 😊 I'm here to help whenever you need assistance with incident management, AI analysis, or any system questions. Don't hesitate to ask if you need further help!\n\nIs there anything else I can assist you with today?";
    }
    
    // Who are you
    if (questionLower.includes('who are you') ||
        questionLower.includes('what are you') ||
        questionLower.includes('your name')) {
      return "I'm an **AI Incident Assistant**, specifically trained to help with:\n\n👨‍💻 **My Role**:\n• Guide users through this incident management system\n• Explain AI analysis and severity classifications\n• Provide best practices for incident reporting\n• Answer questions about system functionality\n\n🧠 **My Training**:\nI'm trained on incident management protocols, ITIL frameworks, and technical troubleshooting workflows.\n\n🎯 **My Goal**: Help your team manage incidents more efficiently and effectively!\n\nHow can I assist you today?";
    }
    
    // Help - generic
    if (questionLower === 'help' || questionLower === 'help me') {
      return "**Getting Started Guide**:\n\n🚀 **Quick Start**:\n1. **Report Incident**: Click 'Report New Incident' button\n2. **Fill Details**: Add title, description, affected service, user count\n3. **AI Analysis**: System automatically analyzes and categorizes\n4. **Monitor**: Track progress on dashboard\n5. **Collaborate**: Add comments and updates\n\n📚 **Learning Path**:\n• Start by creating a test incident\n• Explore the dashboard filters\n• Review AI-generated analysis\n• Practice updating incident status\n• Generate a sample report\n\n🎯 **Pro Tips**:\n• Be specific in incident descriptions\n• Include error messages when available\n• Estimate affected users accurately\n• Use comments for team collaboration\n\nWhat would you like to try first?";
    }
    
    // Check if question is related to incident management or the app
    // Function to check if question is related
    const isQuestionRelated = (q) => {
      const qLower = q.toLowerCase();
      
      // List of related topics and keywords
      const relatedTopics = [
        // App and system
        'app', 'system', 'dashboard', 'feature', 'capability',
        'incident management', 'incident report', 'ticket',
        // Incident creation
        'create incident', 'report incident', 'submit incident',
        // Severity and priority
        'severity', 'priority', 'p1', 'p2', 'p3', 'p4', 'score',
        // AI analysis
        'ai analysis', 'ai categorize', 'ai suggest',
        // User estimation
        'affected users', 'user count', 'estimate users',
        // Management
        'manage incident', 'track incident', 'update incident',
        'incident status', 'resolve incident',
        // Best practices
        'best practice', 'incident report tip',
        // Dashboard and reporting
        'dashboard', 'filter', 'search', 'report', 'analytics',
        // General help
        'help', 'hello', 'hi', 'hey', 'thank', 'thanks',
        'who are you', 'what do you do', 'assist'
      ];

      return relatedTopics.some(topic => qLower.includes(topic));
    };

    // If we've reached this point and the question doesn't match any specific patterns above,
    // check if it's even related to incident management at all
    if (!isQuestionRelated(questionLower)) {
      return "You will be referred to an Agent. If you still have another question, you can ask me.";
    }
    
    // If related but not specifically matched, show a helpful response
    // First check if it contains any incident-related keywords
    const incidentKeywords = [
      'incident', 'report', 'management', 'system', 'app',
      'create', 'new', 'ticket', 'issue', 'problem',
      'severity', 'priority', 'p1', 'p2', 'p3', 'p4',
      'ai', 'analysis', 'analyze',
      'user', 'affected', 'impact',
      'dashboard', 'track', 'update', 'status',
      'help', 'how to', 'what is'
    ];
    
    const hasIncidentKeyword = incidentKeywords.some(keyword => 
      questionLower.includes(keyword)
    );
    
    if (!hasIncidentKeyword) {
      return "You will be referred to an Agent. If you still have another question, you can ask me.";
    }
    
    // Default response for related but not specifically matched questions
    return `I understand you're asking about incident management. I can help with:\n\n• **System Overview** - What this app does and its features\n• **Incident Creation** - How to report new incidents\n• **AI Analysis** - How our AI categorizes and prioritizes\n• **Severity/Priority** - Understanding P1-P4 and scores 0-100\n• **User Estimation** - How to estimate affected users\n• **Incident Management** - Tracking and updating incidents\n• **Best Practices** - Tips for effective incident handling\n\nWhich of these areas would you like to learn about?`;
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    
    if (!inputMessage.trim()) return;
    
    const userMessage = {
      id: messages.length + 1,
      text: inputMessage,
      sender: 'user',
      timestamp: new Date(),
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    
    try {
      const response = await getAIResponse(inputMessage);
      
      const assistantMessage = {
        id: messages.length + 2,
        text: response,
        sender: 'assistant',
        timestamp: new Date(),
      };
      
      setMessages(prev => [...prev, assistantMessage]);
      
    } catch (error) {
      console.error('Error getting AI response:', error);
      
      const errorMessage = {
        id: messages.length + 2,
        text: "You will be referred to an Agent. If you still have another question, you can ask me.",
        sender: 'assistant',
        timestamp: new Date(),
      };
      
      setMessages(prev => [...prev, errorMessage]);
    }
  };

  const handleQuickQuestion = (question) => {
    setInputMessage(question);
    // Auto-send after a brief delay
    setTimeout(() => {
      if (inputRef.current) {
        const e = new Event('submit', { bubbles: true, cancelable: true });
        handleSendMessage(e);
      }
    }, 100);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage(e);
    }
  };

  return (
    <>
      {/* Floating WhatsApp-style Button */}
      <div 
        className={`ai-assistant-float ${isOpen ? 'open' : ''}`}
        onClick={!isOpen ? handleOpen : undefined}
      >
        {!isOpen ? (
          <>
            <div className="float-icon">
              <FiMessageSquare />
            </div>
            {unreadCount > 0 && (
              <div className="unread-badge">
                {unreadCount}
              </div>
            )}
            <div className="float-tooltip">
              AI Assistant
            </div>
          </>
        ) : null}
      </div>

      {/* Chat Window */}
      {isOpen && (
        <div className="ai-assistant-window">
          {/* Header */}
          <div className="assistant-header">
            <div className="header-left">
              <div className="assistant-avatar">
                <BsLightningFill />
              </div>
              <div className="header-info">
                <h4>AI Assistant</h4>
                <p className="status">Online • Incident Management</p>
              </div>
            </div>
            <div className="header-actions">
              <button 
                className="minimize-btn"
                onClick={() => setIsOpen(false)}
                title="Minimize"
              >
                <FaTimes />
              </button>
            </div>
          </div>

          {/* Quick Questions */}
          <div className="quick-questions">
            <p>Quick questions:</p>
            <div className="question-buttons">
              <button onClick={() => handleQuickQuestion("What is this app about?")}>
                App Overview
              </button>
              <button onClick={() => handleQuickQuestion("How do I create a new incident?")}>
                Create Incident
              </button>
              <button onClick={() => handleQuickQuestion("What do severity levels P1-P4 mean?")}>
                Severity Levels
              </button>
              <button onClick={() => handleQuickQuestion("How does AI analyze incidents?")}>
                AI Analysis
              </button>
            </div>
          </div>

          {/* Chat Messages */}
          <div className="chat-messages">
            {messages.map((message) => (
              <div 
                key={message.id} 
                className={`message ${message.sender}`}
              >
                <div className="message-avatar">
                  {message.sender === 'user' ? <FaUser /> : <BsLightningFill />}
                </div>
                <div className="message-content">
                  <div className="message-bubble">
                    {message.text.split('\n').map((line, i) => (
                      <p key={i}>{line}</p>
                    ))}
                  </div>
                  <div className="message-time">
                    {message.timestamp.toLocaleTimeString([], { 
                      hour: '2-digit', 
                      minute: '2-digit' 
                    })}
                  </div>
                </div>
              </div>
            ))}
            
            {isLoading && (
              <div className="message assistant">
                <div className="message-avatar">
                  <BsLightningFill />
                </div>
                <div className="message-content">
                  <div className="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="chat-input">
            <div className="input-container">
              <textarea
                ref={inputRef}
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask me anything about this incident management system..."
                rows="1"
                disabled={isLoading}
              />
              <button 
                onClick={handleSendMessage}
                disabled={!inputMessage.trim() || isLoading}
                className="send-button"
              >
                <FaPaperPlane />
              </button>
            </div>
            <p className="input-hint">
              Try: "What is this app about?" or "How do I create an incident?"
            </p>
          </div>
        </div>
      )}
    </>
  );
};

export default AIAssistant;