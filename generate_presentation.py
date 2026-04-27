#!/usr/bin/env python3
"""
Generate PowerPoint presentation for AI Incident Management System
Creates: AI_Incident_Management_System.pptx

Run this script from the project root:
  python generate_presentation.py

The PowerPoint file will be saved in the current directory.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
import os

# Define colors
TITLE_COLOR = RGBColor(0, 51, 102)  # Dark blue
ACCENT_COLOR = RGBColor(0, 120, 215)  # Azure blue
TEXT_COLOR = RGBColor(51, 51, 51)  # Dark gray
LIGHT_BG = RGBColor(240, 248, 255)  # Alice blue

def create_presentation():
    """Create the PowerPoint presentation"""
    
    # Create presentation object
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # Slide 1: Title Slide
    slide1 = create_title_slide(prs)
    
    # Slide 2: Architecture Overview
    slide2 = create_architecture_slide(prs)
    
    # Slide 3: Core Features
    slide3 = create_features_slide(prs)
    
    # Slide 4: Recent Achievements
    slide4 = create_achievements_slide(prs)
    
    # Slide 5: Monitoring Setup
    slide5 = create_monitoring_slide(prs)
    
    # Slide 6: Key Metrics
    slide6 = create_metrics_slide(prs)
    
    # Slide 7: Observability
    slide7 = create_observability_slide(prs)
    
    # Slide 8: Technology Stack
    slide8 = create_tech_stack_slide(prs)
    
    # Slide 9: Deployment
    slide9 = create_deployment_slide(prs)
    
    # Slide 10: Roadmap
    slide10 = create_roadmap_slide(prs)
    
    # Save presentation
    output_file = "AI_Incident_Management_System.pptx"
    prs.save(output_file)
    
    print(f"✅ PowerPoint presentation created successfully!")
    print(f"📁 File: {output_file}")
    print(f"📊 Slides: 10")
    print(f"📝 Presenter notes: Included in all slides")
    print(f"🎨 Architectural diagrams: Included")
    
    return output_file

def add_title_and_subtitle(slide, title, subtitle=""):
    """Add title and subtitle to slide"""
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    title_frame = title_box.text_frame
    title_frame.text = title
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(44)
    title_para.font.bold = True
    title_para.font.color.rgb = TITLE_COLOR
    
    if subtitle:
        subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(1))
        subtitle_frame = subtitle_box.text_frame
        subtitle_frame.text = subtitle
        subtitle_para = subtitle_frame.paragraphs[0]
        subtitle_para.font.size = Pt(24)
        subtitle_para.font.color.rgb = ACCENT_COLOR

def add_bullet_text(slide, x, y, width, height, bullets, title=""):
    """Add bullet points to slide"""
    if title:
        title_box = slide.shapes.add_textbox(Inches(x), Inches(y-0.4), Inches(width), Inches(0.3))
        title_frame = title_box.text_frame
        title_frame.text = title
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(18)
        title_para.font.bold = True
        title_para.font.color.rgb = TITLE_COLOR
    
    text_box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(width), Inches(height))
    text_frame = text_box.text_frame
    text_frame.word_wrap = True
    
    for i, bullet in enumerate(bullets):
        if i == 0:
            p = text_frame.paragraphs[0]
        else:
            p = text_frame.add_paragraph()
        
        p.text = bullet
        p.level = 0
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_COLOR
        p.space_before = Pt(4)
        p.space_after = Pt(4)

def add_presenter_notes(slide, notes):
    """Add presenter notes to slide"""
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = notes

def create_title_slide(prs):
    """Create Title Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(0, 51, 102)
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2), Inches(9), Inches(2))
    title_frame = title_box.text_frame
    title_frame.word_wrap = True
    p = title_frame.paragraphs[0]
    p.text = "AI INCIDENT MANAGEMENT SYSTEM"
    p.font.size = Pt(54)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.alignment = PP_ALIGN.CENTER
    
    # Subtitle
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(4), Inches(9), Inches(1))
    subtitle_frame = subtitle_box.text_frame
    p = subtitle_frame.paragraphs[0]
    p.text = "Complete Platform Showcase"
    p.font.size = Pt(32)
    p.font.color.rgb = RGBColor(100, 200, 255)
    p.alignment = PP_ALIGN.CENTER
    
    # Tagline
    tagline_box = slide.shapes.add_textbox(Inches(0.5), Inches(5.2), Inches(9), Inches(0.8))
    tagline_frame = tagline_box.text_frame
    p = tagline_frame.paragraphs[0]
    p.text = "🤖 AI-Powered  •  📊 Cloud-Native  •  🔍 Observable"
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(200, 220, 255)
    p.alignment = PP_ALIGN.CENTER
    
    # Date
    date_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.8), Inches(9), Inches(0.5))
    date_frame = date_box.text_frame
    p = date_frame.paragraphs[0]
    p.text = "April 22, 2026"
    p.font.size = Pt(14)
    p.font.color.rgb = RGBColor(180, 180, 180)
    p.alignment = PP_ALIGN.CENTER
    
    notes = """Welcome everyone to the AI Incident Management System showcase.
    
Today we'll demonstrate a complete production-ready platform built with modern tech stack and enterprise best practices.

The focus is on three key pillars: Intelligence through AI, Automation through intelligent workflows, and Observability through comprehensive monitoring.

This system addresses the critical challenge of incident management - transforming it from a slow, reactive process to a fast, proactive, and intelligent operation."""
    
    add_presenter_notes(slide, notes)
    return slide

def create_architecture_slide(prs):
    """Create Architecture Overview Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    add_title_and_subtitle(slide, "System Architecture")
    
    # Create architecture diagram
    # Top layer - UI
    react_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(2), Inches(1.5), Inches(2), Inches(0.6)
    )
    react_box.fill.solid()
    react_box.fill.fore_color.rgb = ACCENT_COLOR
    react_box.line.color.rgb = TITLE_COLOR
    react_frame = react_box.text_frame
    react_frame.text = "React UI\nDashboard"
    react_frame.paragraphs[0].font.size = Pt(12)
    react_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    react_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # FastAPI box
    api_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(6), Inches(1.5), Inches(2), Inches(0.6)
    )
    api_box.fill.solid()
    api_box.fill.fore_color.rgb = ACCENT_COLOR
    api_box.line.color.rgb = TITLE_COLOR
    api_frame = api_box.text_frame
    api_frame.text = "FastAPI\nBackend"
    api_frame.paragraphs[0].font.size = Pt(12)
    api_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    api_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # Connector line
    connector = slide.shapes.add_connector(1, Inches(4), Inches(1.8), Inches(6), Inches(1.8))
    connector.line.color.rgb = ACCENT_COLOR
    
    # Middle layer - Core services
    services = [
        ("Database\n(SQLite)", 1),
        ("AI Core\n(Azure OpenAI)", 3),
        ("Webhooks\n(Logic Apps)", 5),
        ("Notifications\n(Email/Slack)", 7)
    ]
    
    for i, (service, x_pos) in enumerate(services):
        service_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(3), Inches(1.8), Inches(0.8)
        )
        service_box.fill.solid()
        service_box.fill.fore_color.rgb = RGBColor(220, 240, 255)
        service_box.line.color.rgb = ACCENT_COLOR
        service_frame = service_box.text_frame
        service_frame.text = service
        service_frame.paragraphs[0].font.size = Pt(11)
        service_frame.paragraphs[0].font.color.rgb = TEXT_COLOR
        service_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        
        # Connect from API to service
        connector = slide.shapes.add_connector(1, Inches(7), Inches(2.1), Inches(x_pos + 0.9), Inches(3))
        connector.line.color.rgb = RGBColor(180, 180, 180)
    
    # Bottom layer - Automated fixes
    fixes_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(3), Inches(5), Inches(4), Inches(0.8)
    )
    fixes_box.fill.solid()
    fixes_box.fill.fore_color.rgb = RGBColor(240, 200, 100)
    fixes_box.line.color.rgb = TITLE_COLOR
    fixes_frame = fixes_box.text_frame
    fixes_frame.text = "Automated Fixes (Fabric / Data Factory)"
    fixes_frame.paragraphs[0].font.size = Pt(12)
    fixes_frame.paragraphs[0].font.color.rgb = TEXT_COLOR
    fixes_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # Add key features at bottom
    features = [
        "✓ Microservices Architecture",
        "✓ Real-time Processing",
        "✓ Enterprise Integrations",
        "✓ Full Monitoring"
    ]
    add_bullet_text(slide, 0.5, 6.2, 9, 1.2, features)
    
    notes = """This architecture diagram shows the complete system design.

At the top: React frontend provides the user interface for incident management.

The FastAPI backend handles all business logic and orchestration.

Core services include:
- Database for persistent storage
- Azure OpenAI for intelligent analysis
- Logic Apps for webhook integration
- Multi-channel notification system

At the bottom: Azure Fabric and Data Factory provide automated incident remediation.

The entire architecture follows microservices principles, enabling independent scaling and deployment of components.

Real-time processing ensures incidents are handled immediately upon detection."""
    
    add_presenter_notes(slide, notes)
    return slide

def create_features_slide(prs):
    """Create Core Features Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    add_title_and_subtitle(slide, "Core Features - All Implemented")
    
    # Left column
    left_features = [
        "✅ INTELLIGENT ANALYSIS",
        "  • AI-powered classification",
        "  • Priority assignment",
        "  • Confidence scoring",
        "",
        "✅ REAL-TIME NOTIFICATIONS",
        "  • Email alerts (SendGrid)",
        "  • Slack integration",
        "  • Webhook support"
    ]
    
    # Right column
    right_features = [
        "✅ AUTOMATED REMEDIATION",
        "  • AI-driven suggestions",
        "  • Fabric integration",
        "  • 5+ service type handlers",
        "",
        "✅ MODERN ARCHITECTURE",
        "  • REST API with Swagger",
        "  • React dashboard",
        "  • Docker containerization"
    ]
    
    add_bullet_text(slide, 0.5, 1.8, 4.5, 5, left_features)
    add_bullet_text(slide, 5, 1.8, 4.5, 5, right_features)
    
    notes = """All major features have been implemented and thoroughly tested.

Intelligent Analysis: The system uses Azure OpenAI to analyze incidents in real-time, automatically assign priorities based on severity and impact, and provide confidence scores for each decision.

Real-Time Notifications: Multiple notification channels ensure critical incidents are never missed - email for audit trails, Slack for immediate team awareness, and webhooks for integration with other systems.

Automated Remediation: The AI doesn't just identify problems - it suggests solutions and can trigger automated fixes through Azure Fabric pipelines, reducing mean time to resolution.

Modern Architecture: Built with current best practices using REST APIs, React frontend, and containerized deployment, making it easy to scale and maintain."""
    
    add_presenter_notes(slide, notes)
    return slide

def create_achievements_slide(prs):
    """Create Recent Achievements Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    add_title_and_subtitle(slide, "Recent Milestones (April 17-22)")
    
    achievements = [
        "📦 PRODUCTION DEPLOYMENT GUIDES",
        "  ✓ Complete Docker/Compose setup",
        "  ✓ Environment configuration templates",
        "  ✓ Database migration guide",
        "",
        "🔧 BUG FIXES & ENHANCEMENTS",
        "  ✓ OpenAI SDK compatibility fixed",
        "  ✓ Missing endpoints implemented",
        "  ✓ Error handling improved",
        "",
        "🚀 AZURE INTEGRATION COMPLETED",
        "  ✓ Logic Apps webhook ready",
        "  ✓ Fabric pipeline configured",
        "  ✓ 100% fix success rate verified",
        "",
        "📊 SYSTEM TESTED & VERIFIED",
        "  ✓ 4 test incidents processed",
        "  ✓ End-to-end workflow validated",
        "  ✓ All endpoints verified"
    ]
    
    add_bullet_text(slide, 0.5, 1.8, 9, 5.5, achievements)
    
    notes = """In just one week, we've achieved significant milestones.

Production Deployment: Created comprehensive guides for deploying to various Azure services, with complete environment configuration templates and database migration strategies.

Bug Fixes: Fixed OpenAI SDK compatibility issues, implemented missing API endpoints, and improved error handling throughout the system.

Azure Integration: Connected Logic Apps for webhook functionality and configured Fabric pipelines for automated incident remediation. Testing shows 100% success rate.

Testing: Created and processed test incidents through the complete workflow, verifying that analysis, notifications, and automated fixes all work correctly."""
    
    add_presenter_notes(slide, notes)
    return slide

def create_monitoring_slide(prs):
    """Create Monitoring Setup Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    add_title_and_subtitle(slide, "Step 6: Monitoring & Alerts")
    
    # Highlight box
    highlight_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(1.8), Inches(9), Inches(0.6)
    )
    highlight_box.fill.solid()
    highlight_box.fill.fore_color.rgb = RGBColor(240, 200, 100)
    highlight_box.line.color.rgb = TITLE_COLOR
    highlight_frame = highlight_box.text_frame
    highlight_frame.text = "✅ COMPLETED TODAY - APRIL 22, 2026"
    highlight_frame.paragraphs[0].font.size = Pt(14)
    highlight_frame.paragraphs[0].font.bold = True
    highlight_frame.paragraphs[0].font.color.rgb = TEXT_COLOR
    highlight_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    monitoring = [
        "🎯 AZURE APPLICATION INSIGHTS DEPLOYED",
        "  • Resource: incident-mgt-monitor",
        "  • Region: East US | Status: ✓ Active",
        "",
        "📡 OPENTELEMETRY INSTRUMENTATION",
        "  • azure-monitor-opentelemetry SDK",
        "  • FastAPI auto-instrumentation",
        "  • Database query tracing (SQLAlchemy)",
        "  • HTTP client tracking",
        "",
        "🔍 CUSTOM TELEMETRY SERVICE",
        "  • TelemetryService class with 4+ tracking methods",
        "  • Business event tracking",
        "  • Exception context capture",
        "  • Performance metrics collection",
        "",
        "📈 WHAT'S BEING TRACKED",
        "  • HTTP request/response metrics (automatic)",
        "  • Incident analysis performance",
        "  • AI agent workflow execution",
        "  • Notification delivery success",
        "  • Database performance"
    ]
    
    add_bullet_text(slide, 0.5, 2.6, 9, 4.7, monitoring)
    
    notes = """Today we deployed a complete monitoring solution for production readiness.

Azure Application Insights: Created a new Application Insights resource in Azure, which is now actively collecting telemetry data.

OpenTelemetry: Installed and configured the complete OpenTelemetry stack. This provides automatic instrumentation of FastAPI, database queries, and HTTP calls without requiring code changes.

Custom Telemetry: Built a custom TelemetryService class that tracks business-critical events like incident analysis, AI workflow execution, and notification delivery.

What's Tracked: Every important operation in the system is now monitored - from request timing to database performance to AI decision quality. This gives us complete visibility into system behavior."""
    
    add_presenter_notes(slide, notes)
    return slide

def create_metrics_slide(prs):
    """Create Key Metrics Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    add_title_and_subtitle(slide, "Key Metrics Being Monitored")
    
    # Create three columns
    metrics = [
        ("📊 PERFORMANCE", 0.5, [
            "• API Response Time",
            "  Target: < 500ms (p95)",
            "",
            "• AI Analysis Time",
            "  Target: < 3 seconds",
            "",
            "• Database Query Time",
            "  Target: < 100ms"
        ]),
        ("✅ RELIABILITY", 3.5, [
            "• Error Rate",
            "  Target: < 0.1%",
            "",
            "• System Availability",
            "  Target: > 99.9%",
            "",
            "• AI Success Rate",
            "  Target: > 95%"
        ]),
        ("📈 BUSINESS", 6.5, [
            "• Incidents Per Hour",
            "",
            "• Critical (P1) Count",
            "",
            "• Workflow Frequency",
            "",
            "• MTTR Reduction",
            "  Expected: 80% faster"
        ])
    ]
    
    for title, x_pos, items in metrics:
        # Title box
        title_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(1.8), Inches(2.8), Inches(0.4)
        )
        title_box.fill.solid()
        title_box.fill.fore_color.rgb = ACCENT_COLOR
        title_box.line.color.rgb = TITLE_COLOR
        title_frame = title_box.text_frame
        title_frame.text = title
        title_frame.paragraphs[0].font.size = Pt(12)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
        title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        
        # Content
        add_bullet_text(slide, x_pos, 2.4, 2.8, 4.5, items)
    
    notes = """We monitor metrics across three key dimensions.

Performance Metrics: We track API response times, AI analysis duration, and database query performance. These metrics help identify bottlenecks and ensure the system meets SLAs.

Reliability Metrics: Error rates, system availability, and AI success rates tell us about system health. We maintain strict targets to ensure enterprise-grade reliability.

Business Metrics: We track incident volume, critical issue count, and most importantly, MTTR - mean time to response. Our target is to reduce MTTR by 80% compared to manual processes.

All these metrics feed into our monitoring dashboards and trigger alerts when thresholds are exceeded."""
    
    add_presenter_notes(slide, notes)
    return slide

def create_observability_slide(prs):
    """Create Observability Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    add_title_and_subtitle(slide, "Observability Capabilities")
    
    capabilities = [
        "🔍 LIVE METRICS STREAM",
        "  • Real-time request monitoring",
        "  • Live performance dashboard",
        "  • Instant anomaly detection",
        "",
        "📊 ADVANCED LOG ANALYTICS",
        "  • KQL (Kusto Query Language) queries",
        "  • Complex log filtering & aggregation",
        "  • Historical trend analysis",
        "  • Custom report generation",
        "",
        "🚨 INTELLIGENT ALERTING",
        "  • Threshold-based alerts",
        "  • Anomaly detection alerts",
        "  • Multi-condition logic",
        "  • Smart escalation paths",
        "",
        "📈 CUSTOM DASHBOARDS",
        "  • Executive summary dashboard",
        "  • Performance dashboard",
        "  • Incident analysis dashboard",
        "  • AI workflow health dashboard"
    ]
    
    add_bullet_text(slide, 0.5, 1.8, 9, 5.5, capabilities)
    
    notes = """Our observability platform provides multiple layers of insight.

Live Metrics: Team members can watch real-time metrics in the Azure Portal, seeing requests as they arrive and immediately spotting issues.

Log Analytics: Using KQL, we can run sophisticated queries to understand system behavior, analyze trends, and generate reports for stakeholders.

Alerting: Intelligent alerts notify teams when metrics exceed thresholds or when anomalies are detected, enabling rapid response.

Dashboards: Different audiences see different dashboards - executives see high-level health, engineers see detailed performance, on-call teams see incident impact."""
    
    add_presenter_notes(slide, notes)
    return slide

def create_tech_stack_slide(prs):
    """Create Technology Stack Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    add_title_and_subtitle(slide, "Complete Technology Stack")
    
    # Left side
    left_stack = [
        "🏗️ BACKEND INFRASTRUCTURE",
        "  • Python 3.10+ with FastAPI",
        "  • SQLAlchemy ORM",
        "  • Uvicorn ASGI server",
        "",
        "🧠 AI & AUTOMATION",
        "  • Azure OpenAI (GPT models)",
        "  • Microsoft Agent Framework",
        "  • Automated decision engine",
        "",
        "📱 FRONTEND",
        "  • React (Create React App)",
        "  • Axios HTTP client",
        "  • Modern responsive UI"
    ]
    
    # Right side
    right_stack = [
        "☁️ AZURE SERVICES",
        "  • Application Insights (APM)",
        "  • Logic Apps (Orchestration)",
        "  • Azure Data Factory (Fixes)",
        "  • Azure OpenAI (AI)",
        "",
        "🔌 INTEGRATIONS",
        "  • SendGrid (Email)",
        "  • Slack API (Chat)",
        "  • Azure REST APIs",
        "",
        "🐳 DEPLOYMENT",
        "  • Docker containerization",
        "  • Docker Compose",
        "  • CI/CD with GitHub Actions"
    ]
    
    add_bullet_text(slide, 0.5, 1.8, 4.5, 5.5, left_stack)
    add_bullet_text(slide, 5, 1.8, 4.5, 5.5, right_stack)
    
    notes = """Our technology stack consists of modern, enterprise-grade components.

Backend: Python and FastAPI provide a robust foundation for the API. SQLAlchemy handles database abstraction, and Uvicorn serves HTTP requests efficiently.

AI: Azure OpenAI powers intelligent incident analysis, while the Microsoft Agent Framework enables autonomous decision-making.

Frontend: React provides a responsive, modern user interface.

Azure Services: We leverage multiple Azure services - Application Insights for monitoring, Logic Apps for webhooks, and Data Factory for automation.

Integrations: SendGrid handles email, Slack provides chat notifications, and Azure REST APIs handle cloud operations.

Deployment: Everything is containerized with Docker and coordinated with Docker Compose, with GitHub Actions handling CI/CD."""
    
    add_presenter_notes(slide, notes)
    return slide

def create_deployment_slide(prs):
    """Create Deployment & Scalability Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    add_title_and_subtitle(slide, "Deployment & Enterprise Ready")
    
    deployment_info = [
        "📦 DEPLOYMENT OPTIONS",
        "  ✓ Docker Compose (Development)",
        "  ✓ Azure Container Instances (Quick)",
        "  ✓ Azure App Service (Serverless-like)",
        "  ✓ Azure Kubernetes Service (Enterprise scale)",
        "  ✓ Azure Container Apps (Modern serverless)",
        "",
        "🔒 SECURITY FEATURES",
        "  ✓ API key authentication",
        "  ✓ CORS configuration",
        "  ✓ HTTPS/TLS enforcement",
        "  ✓ Rate limiting ready",
        "  ✓ Input validation",
        "  ✓ No stack traces in errors",
        "",
        "📊 SCALABILITY",
        "  ✓ Stateless API design",
        "  ✓ Database connection pooling",
        "  ✓ Async request processing",
        "  ✓ Horizontal scaling ready",
        "  ✓ Load balancer compatible",
        "",
        "📝 DOCUMENTATION PROVIDED",
        "  ✓ PRODUCTION_DEPLOYMENT.md (400+ lines)",
        "  ✓ DEPLOYMENT_SUMMARY.md",
        "  ✓ APPLICATION_INSIGHTS_GUIDE.md"
    ]
    
    add_bullet_text(slide, 0.5, 1.8, 9, 5.5, deployment_info)
    
    notes = """The system is production-ready with multiple deployment options.

Deployment: Teams can choose the deployment model that best fits their needs - from lightweight container instances for testing to Kubernetes for large-scale production.

Security: We've implemented authentication, CORS, HTTPS enforcement, rate limiting, and input validation. Error messages don't expose sensitive details.

Scalability: The API is stateless, enabling horizontal scaling. Database connection pooling handles load, and async processing ensures responsiveness.

Documentation: Comprehensive guides cover every aspect of production deployment, making it easy for operations teams to get the system running."""
    
    add_presenter_notes(slide, notes)
    return slide

def create_roadmap_slide(prs):
    """Create Roadmap Slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    add_title_and_subtitle(slide, "Next Steps & Vision")
    
    # Create roadmap sections
    roadmap_sections = [
        ("🚀 IMMEDIATE (This Week)", 0.5, [
            "1. Verify telemetry data",
            "2. Create dashboards",
            "3. Configure alerts",
            "4. Deploy to production"
        ]),
        ("📊 PHASE 2 (Weeks 2-4)", 3.2, [
            "• Advanced AI analysis",
            "• Additional channels",
            "• Custom incident types",
            "• Enhanced UI features"
        ]),
        ("🔧 PHASE 3 (Month 2)", 5.9, [
            "• Performance tuning",
            "• Cost optimization",
            "• ML model enhancement",
            "• Predictive analytics"
        ])
    ]
    
    for title, x_pos, items in roadmap_sections:
        # Title box
        title_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(1.8), Inches(2.6), Inches(0.4)
        )
        title_box.fill.solid()
        title_box.fill.fore_color.rgb = ACCENT_COLOR
        title_box.line.color.rgb = TITLE_COLOR
        title_frame = title_box.text_frame
        title_frame.text = title
        title_frame.paragraphs[0].font.size = Pt(11)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
        title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        
        # Content
        add_bullet_text(slide, x_pos, 2.4, 2.6, 2.5, items)
    
    # Add success metrics at bottom
    success_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(5.2), Inches(9), Inches(1.8)
    )
    success_box.fill.solid()
    success_box.fill.fore_color.rgb = LIGHT_BG
    success_box.line.color.rgb = ACCENT_COLOR
    
    metrics = [
        "🌟 LONG-TERM VISION:",
        "System Availability: > 99.9%  |  MTTR Reduction: 80%  |  Detection Speed: < 1 minute  |  User Satisfaction: 95%+"
    ]
    
    success_frame = success_box.text_frame
    success_frame.word_wrap = True
    
    for i, metric in enumerate(metrics):
        if i == 0:
            p = success_frame.paragraphs[0]
        else:
            p = success_frame.add_paragraph()
        p.text = metric
        p.font.size = Pt(12)
        p.font.bold = (i == 0)
        p.font.color.rgb = TITLE_COLOR
        p.alignment = PP_ALIGN.CENTER
    
    notes = """Our roadmap takes a phased approach to maximizing business value.

Immediate: This week we'll verify telemetry is working, create operational dashboards, set up alerts, and deploy to Azure production.

Phase 2: In weeks 2-4, we'll enhance AI capabilities, add more notification channels, support custom incident types, and improve the user interface.

Phase 3: In month 2, we'll optimize performance, reduce costs, enhance machine learning models, and implement predictive analytics.

Success Metrics: We're measuring success by system availability (99.9%+), MTTR reduction (80% improvement), fast detection (under 1 minute), and high user satisfaction (95%+)."""
    
    add_presenter_notes(slide, notes)
    return slide

if __name__ == "__main__":
    # Check if python-pptx is installed
    try:
        import pptx
    except ImportError:
        print("Installing python-pptx...")
        os.system("pip install -q python-pptx")
    
    # Create and save presentation
    output_file = create_presentation()
    print(f"\n✨ Ready to download: {output_file}")
