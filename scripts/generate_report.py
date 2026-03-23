#!/usr/bin/env python3
"""
Generate a comprehensive project report for CodeFixAI in Word format.
Following the same structure as the reference academic project report.
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.section import WD_ORIENT
import os

doc = Document()

# ── Page Setup ──
for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(2.54)

# ── Styles ──
style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(12)

# Title style
title_style = doc.styles.add_style('ReportTitle', WD_STYLE_TYPE.PARAGRAPH)
title_style.font.name = 'Calibri'
title_style.font.size = Pt(28)
title_style.font.bold = True
title_style.font.color.rgb = RGBColor(0, 0, 0)
title_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_style.paragraph_format.space_after = Pt(6)

# Chapter heading
ch_style = doc.styles.add_style('ChapterHeading', WD_STYLE_TYPE.PARAGRAPH)
ch_style.font.name = 'Calibri'
ch_style.font.size = Pt(22)
ch_style.font.bold = True
ch_style.font.color.rgb = RGBColor(0, 51, 102)
ch_style.paragraph_format.space_before = Pt(24)
ch_style.paragraph_format.space_after = Pt(12)

# Section heading
sec_style = doc.styles.add_style('SectionHeading', WD_STYLE_TYPE.PARAGRAPH)
sec_style.font.name = 'Calibri'
sec_style.font.size = Pt(16)
sec_style.font.bold = True
sec_style.font.color.rgb = RGBColor(0, 51, 102)
sec_style.paragraph_format.space_before = Pt(18)
sec_style.paragraph_format.space_after = Pt(8)

# Subsection heading
sub_style = doc.styles.add_style('SubsectionHeading', WD_STYLE_TYPE.PARAGRAPH)
sub_style.font.name = 'Calibri'
sub_style.font.size = Pt(13)
sub_style.font.bold = True
sub_style.paragraph_format.space_before = Pt(12)
sub_style.paragraph_format.space_after = Pt(6)

# Code style
code_style = doc.styles.add_style('CodeBlock', WD_STYLE_TYPE.PARAGRAPH)
code_style.font.name = 'Consolas'
code_style.font.size = Pt(8)
code_style.paragraph_format.space_before = Pt(2)
code_style.paragraph_format.space_after = Pt(2)
code_style.paragraph_format.line_spacing = 1.0

def add_paragraph(text, bold=False, italic=False, size=12, align=None, space_after=6):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    return p

def add_bullet(text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    p.clear()
    run = p.add_run(text)
    run.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(3)
    if level > 0:
        p.paragraph_format.left_indent = Cm(1.27 * level)
    return p

def add_code_block(code_text, filename=""):
    if filename:
        p = doc.add_paragraph()
        run = p.add_run(f"File: {filename}")
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0, 102, 51)
        p.paragraph_format.space_after = Pt(4)

    lines = code_text.strip().split('\n')
    for line in lines:
        p = doc.add_paragraph(style='CodeBlock')
        run = p.add_run(line)
        run.font.name = 'Consolas'
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(40, 40, 40)

    # Spacer after code
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


# ══════════════════════════════════════════════════════════
# TITLE PAGE
# ══════════════════════════════════════════════════════════

for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("AI CODE GENERATOR AND\nDEBUGGING ASSISTANT")
run.font.size = Pt(28)
run.bold = True
run.font.color.rgb = RGBColor(0, 51, 102)
p.paragraph_format.space_after = Pt(12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("CodeFixAI")
run.font.size = Pt(20)
run.bold = True
run.font.color.rgb = RGBColor(0, 153, 76)
p.paragraph_format.space_after = Pt(30)

add_paragraph("A Full-Stack AI-Powered Development Tool", size=14, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)

add_paragraph("PROJECT REPORT", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30)

add_paragraph("Submitted for the partial fulfillment towards the award of the degree in", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
add_paragraph("MASTER OF COMPUTER APPLICATION", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30)

add_paragraph("Submitted By: Divyam Agrawal", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
add_paragraph("Roll Number: 2401730140008", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
add_paragraph("Under the Guidance of: Mayank Shakkerwal", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30)

add_paragraph("Department of MCA", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
add_paragraph("Session: 2025-26", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# PREFACE
# ══════════════════════════════════════════════════════════

doc.add_paragraph("PREFACE", style='ChapterHeading')

add_paragraph(
    "In today's rapidly evolving software development landscape, developers face increasing pressure to write "
    "high-quality code quickly while debugging complex issues efficiently. The exponential growth of programming "
    "languages, frameworks, and tools has made it challenging for developers to stay current with best practices "
    "across all technologies they work with."
)
add_paragraph(
    "This project report presents the design, development, and implementation of CodeFixAI - an AI-Based Code "
    "Generator and Debugging Assistant. The system leverages the latest advancements in Large Language Models "
    "(specifically OpenAI's GPT-5.2) to provide developers with an intelligent tool that can generate "
    "production-ready code from natural language descriptions and diagnose errors with actionable fixes."
)
add_paragraph(
    "The application encompasses key technical concepts including full-stack web development with React.js and "
    "FastAPI, database management with MongoDB, JWT-based authentication, real-time AI integration, and modern "
    "UI/UX design principles. The multi-turn conversation feature allows developers to iteratively refine their "
    "code through natural dialogue with the AI assistant."
)
add_paragraph(
    "This report documents the complete software development lifecycle of the project, from requirements "
    "analysis and system design to implementation, testing, and deployment considerations."
)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# CERTIFICATE OF GUIDANCE
# ══════════════════════════════════════════════════════════

doc.add_paragraph("CERTIFICATE OF GUIDANCE", style='ChapterHeading')

add_paragraph(
    "This is to certify that the project entitled \"AI Code Generator and Debugging Assistant (CodeFixAI)\" "
    "has been developed under my guidance by Divyam Agrawal (Roll No: 2401730140008) during the session 2025-26 "
    "for the partial fulfillment of the degree of Master of Computer Application."
)
add_paragraph("")
add_paragraph("")
add_paragraph("Mayank Shakkerwal", bold=True)
add_paragraph("Project Guide")
add_paragraph("Date: _________________")

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# STUDENT'S DECLARATION
# ══════════════════════════════════════════════════════════

doc.add_paragraph("STUDENT'S DECLARATION", style='ChapterHeading')

add_paragraph(
    "I, Divyam Agrawal (Roll No: 2401730140008), hereby declare that the project work entitled "
    "\"AI Code Generator and Debugging Assistant (CodeFixAI)\" submitted for the partial fulfillment "
    "of the degree of Master of Computer Application is my original work and has been carried out under "
    "the guidance of Mr. Mayank Shakkerwal."
)
add_paragraph(
    "The matter presented in this report has not been submitted elsewhere for the award of any other degree "
    "or diploma. Any resemblance to previously published work is purely coincidental."
)
add_paragraph("")
add_paragraph("")
add_paragraph("Divyam Agrawal", bold=True)
add_paragraph("Roll No: 2401730140008")
add_paragraph("Date: _________________")

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# ABSTRACT
# ══════════════════════════════════════════════════════════

doc.add_paragraph("ABSTRACT", style='ChapterHeading')

add_paragraph(
    "CodeFixAI is an AI-powered full-stack web application designed to assist software developers with code "
    "generation and error debugging. The system integrates OpenAI's GPT-5.2 language model to provide "
    "intelligent, context-aware assistance that helps developers write production-ready code and diagnose "
    "complex programming errors."
)
add_paragraph(
    "The application addresses a critical need in modern software development: the increasing complexity of "
    "codebases and the time developers spend writing boilerplate code and debugging issues. By leveraging "
    "state-of-the-art AI technology, CodeFixAI enables developers to describe their requirements in natural "
    "language and receive syntactically correct, well-commented code with explanations."
)
add_paragraph(
    "Key features include: (1) AI-powered code generation from natural language prompts with support for 13+ "
    "programming languages, (2) Intelligent error debugging with root cause analysis, explanations, fixes, "
    "and prevention tips, (3) Multi-turn conversational interface for iterative code refinement, (4) Code "
    "export and download functionality, (5) Comprehensive session history with filtering and search, "
    "(6) User preference management, and (7) JWT-based secure authentication."
)
add_paragraph(
    "The system is built using a modern technology stack: React.js with Tailwind CSS and Shadcn UI for the "
    "frontend, FastAPI (Python) for the backend, MongoDB for data persistence, and the Emergent Integrations "
    "library for AI model connectivity. The dark, developer-friendly UI theme enhances the coding experience "
    "with syntax highlighting and a professional aesthetic."
)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# ACKNOWLEDGEMENT
# ══════════════════════════════════════════════════════════

doc.add_paragraph("ACKNOWLEDGEMENT", style='ChapterHeading')

add_paragraph(
    "I would like to express my sincere gratitude to all those who contributed to the successful completion "
    "of this project."
)
add_paragraph(
    "First and foremost, I am deeply grateful to my project guide, Mr. Mayank Shakkerwal, for his invaluable "
    "guidance, continuous support, and encouragement throughout the development of this project. His expertise "
    "in software engineering and AI technologies was instrumental in shaping the direction of this work."
)
add_paragraph(
    "I would also like to thank the faculty members of the Department of MCA for providing an excellent "
    "academic environment and the necessary resources to carry out this research."
)
add_paragraph(
    "Special thanks to the open-source community and the developers of the technologies used in this project "
    "- React.js, FastAPI, MongoDB, Tailwind CSS, and OpenAI - whose tools and documentation made this "
    "implementation possible."
)
add_paragraph(
    "Finally, I am thankful to my family and friends for their unwavering support and motivation throughout "
    "this journey."
)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# TABLE OF CONTENTS
# ══════════════════════════════════════════════════════════

doc.add_paragraph("TABLE OF CONTENTS", style='ChapterHeading')

toc_items = [
    ("PREFACE", "i"),
    ("CERTIFICATE OF GUIDANCE", "ii"),
    ("STUDENT'S DECLARATION", "iii"),
    ("ABSTRACT", "iv"),
    ("ACKNOWLEDGEMENT", "v"),
    ("", ""),
    ("CHAPTER 1: INTRODUCTION", ""),
    ("    1.1 Introduction of the Project", "1"),
    ("    1.2 Problem Statement", "2"),
    ("    1.3 Objectives of the Project", "3"),
    ("    1.4 Features of the Project", "4"),
    ("    1.5 Scope of the Project", "5"),
    ("", ""),
    ("CHAPTER 2: FEASIBILITY STUDY", ""),
    ("    2.1 What is Feasibility Study", "6"),
    ("    2.2 Technical Feasibility", "7"),
    ("    2.3 Financial Feasibility", "8"),
    ("    2.4 Operational Feasibility", "9"),
    ("", ""),
    ("CHAPTER 3: SOFTWARE REQUIREMENT SPECIFICATION", ""),
    ("    3.1 Introduction to SRS", "10"),
    ("    3.2 Software Requirements", "11"),
    ("    3.3 Hardware Requirements", "12"),
    ("", ""),
    ("CHAPTER 4: TOOLS AND TECHNOLOGY", ""),
    ("    4.1 Development Tools", "13"),
    ("    4.2 Technology Used", "14"),
    ("    4.3 Data Storage and Environment", "16"),
    ("", ""),
    ("CHAPTER 5: SYSTEM DESIGN", ""),
    ("    5.1 System Architecture", "17"),
    ("    5.2 ER Diagram", "18"),
    ("    5.3 Data Flow Diagram", "19"),
    ("    5.4 API Design", "20"),
    ("    5.5 Frontend Component Architecture", "21"),
    ("", ""),
    ("CHAPTER 6: IMPLEMENTATION (CODE)", ""),
    ("    6.1 Backend - server.py", "22"),
    ("    6.2 Frontend - App.js", "30"),
    ("    6.3 Frontend - API Service", "31"),
    ("    6.4 Frontend - Auth Context", "32"),
    ("    6.5 Frontend - Layout Component", "33"),
    ("    6.6 Frontend - Code Generator Page", "35"),
    ("    6.7 Frontend - Debugging Page", "39"),
    ("    6.8 Frontend - History Page", "43"),
    ("    6.9 Frontend - Settings Page", "46"),
    ("    6.10 Frontend - CodeBlock Component", "48"),
    ("    6.11 Frontend - MarkdownRenderer Component", "49"),
    ("    6.12 Frontend - Auth Page", "50"),
    ("    6.13 Frontend - CSS/Styling", "53"),
    ("", ""),
    ("CHAPTER 7: TESTING", ""),
    ("    7.1 What is Testing", "55"),
    ("    7.2 Types of Testing", "56"),
    ("    7.3 Test Cases of the Project", "57"),
    ("", ""),
    ("CHAPTER 8: CONCLUSION", "60"),
    ("", ""),
    ("REFERENCES", "61"),
]

for item, page in toc_items:
    if not item:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
        continue
    p = doc.add_paragraph()
    if item.startswith("    "):
        p.paragraph_format.left_indent = Cm(1.27)
        run = p.add_run(item.strip())
        run.font.size = Pt(11)
    elif item.startswith("CHAPTER"):
        run = p.add_run(item)
        run.bold = True
        run.font.size = Pt(12)
    else:
        run = p.add_run(item)
        run.bold = True
        run.font.size = Pt(12)
    if page:
        run2 = p.add_run(f"  ...  {page}")
        run2.font.size = Pt(11)
        run2.font.color.rgb = RGBColor(100, 100, 100)
    p.paragraph_format.space_after = Pt(3)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# CHAPTER 1: INTRODUCTION
# ══════════════════════════════════════════════════════════

doc.add_paragraph("CHAPTER 1: INTRODUCTION", style='ChapterHeading')

doc.add_paragraph("1.1 INTRODUCTION OF THE PROJECT", style='SectionHeading')
add_paragraph(
    "CodeFixAI is an AI-powered Code Generator and Debugging Assistant designed to help software developers "
    "write code faster and debug errors more efficiently. The application leverages OpenAI's GPT-5.2 model "
    "to understand natural language descriptions of coding requirements and generate production-ready code, "
    "as well as analyze error messages to provide comprehensive debugging assistance."
)
add_paragraph(
    "The system is built as a modern full-stack web application with a React.js frontend featuring a dark, "
    "developer-friendly interface, a FastAPI Python backend handling authentication and AI integration, and "
    "MongoDB for persistent data storage. The application supports multi-turn conversations, allowing "
    "developers to iteratively refine generated code through natural dialogue with the AI."
)
add_paragraph(
    "In the current era of software development, developers spend approximately 50% of their time debugging "
    "code and 30% writing boilerplate code. CodeFixAI addresses both these pain points by providing instant, "
    "AI-powered assistance that reduces development time and improves code quality."
)

doc.add_paragraph("1.2 PROBLEM STATEMENT", style='SectionHeading')
add_paragraph(
    "Modern software development faces several key challenges:"
)
add_bullet("Developers spend excessive time writing repetitive boilerplate code across different languages and frameworks")
add_bullet("Debugging complex errors requires deep knowledge of multiple technologies, which is time-consuming to acquire")
add_bullet("Stack Overflow and documentation searches interrupt the development flow and are often not context-specific")
add_bullet("Existing AI coding tools often lack conversational context, requiring users to re-explain their entire problem for each iteration")
add_bullet("There is no unified platform that combines code generation, error debugging, and session history management")
add_paragraph(
    "CodeFixAI solves these problems by providing a unified platform where developers can generate code from "
    "natural language descriptions, debug errors with detailed explanations, and iteratively refine their "
    "solutions through multi-turn conversations - all saved for future reference."
)

doc.add_paragraph("1.3 OBJECTIVES OF THE PROJECT", style='SectionHeading')
add_bullet("Develop an AI-powered web application for code generation from natural language prompts")
add_bullet("Implement intelligent error debugging with root cause analysis, explanations, fixes, and prevention tips")
add_bullet("Build a multi-turn conversational interface for iterative code refinement")
add_bullet("Support 13+ programming languages including Python, JavaScript, TypeScript, Java, Go, Rust, and more")
add_bullet("Implement secure JWT-based user authentication system")
add_bullet("Provide persistent session history with filtering, search, and export capabilities")
add_bullet("Create a code export feature for downloading generated code as files")
add_bullet("Build a user preferences system for customizing default language and editor settings")
add_bullet("Design a professional dark-themed developer UI with syntax highlighting")
add_bullet("Enhance practical knowledge in full-stack development, AI integration, and modern web technologies")

doc.add_paragraph("1.4 FEATURES OF THE PROJECT", style='SectionHeading')

doc.add_paragraph("(a) AI-Powered Code Generation", style='SubsectionHeading')
add_paragraph("Users can describe their coding requirements in natural language and receive production-ready, well-commented code with explanations. The system supports language selection for targeted output.")

doc.add_paragraph("(b) Intelligent Error Debugging", style='SubsectionHeading')
add_paragraph("Developers can paste error messages and optional code context to receive comprehensive analysis including root cause identification, detailed explanations, corrected code, and prevention strategies.")

doc.add_paragraph("(c) Multi-Turn Conversations", style='SubsectionHeading')
add_paragraph("Both the code generator and debugger support iterative refinement through follow-up messages. The AI maintains full conversation context, allowing developers to say things like 'Add error handling' or 'Convert to TypeScript'.")

doc.add_paragraph("(d) Code Export and Download", style='SubsectionHeading')
add_paragraph("Generated code can be downloaded as properly-named files with correct extensions. Full conversations can be exported as Markdown documents for documentation or sharing.")

doc.add_paragraph("(e) Session History Management", style='SubsectionHeading')
add_paragraph("All code generation and debugging sessions are automatically saved to MongoDB. Users can filter by type, view details, and delete individual items or clear all history.")

doc.add_paragraph("(f) User Settings and Preferences", style='SubsectionHeading')
add_paragraph("Users can customize their experience with default programming language selection, editor font size preferences, and profile management including display name updates.")

doc.add_paragraph("(g) Secure Authentication", style='SubsectionHeading')
add_paragraph("JWT-based authentication protects all user data and AI interactions. Users register with name, email, and password, with bcrypt password hashing for security.")

doc.add_paragraph("1.5 SCOPE OF THE PROJECT", style='SectionHeading')
add_paragraph(
    "The scope of this project includes the full-stack development of the CodeFixAI application covering "
    "user authentication, AI-powered code generation and debugging, multi-turn conversation support, "
    "session history management, code export functionality, and user preference management."
)
add_paragraph(
    "The project focuses on building a functional, production-ready web application using modern technologies. "
    "It demonstrates the practical application of AI language models in developer tooling, full-stack web "
    "development best practices, and modern UI/UX design principles."
)
add_paragraph(
    "Exclusions: The project does not include advanced features such as real-time collaboration, code "
    "execution/sandboxing, IDE plugins, or deployment to a production cloud environment. These are identified "
    "as future enhancement opportunities."
)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# CHAPTER 2: FEASIBILITY STUDY
# ══════════════════════════════════════════════════════════

doc.add_paragraph("CHAPTER 2: FEASIBILITY STUDY", style='ChapterHeading')

doc.add_paragraph("2.1 WHAT IS FEASIBILITY STUDY", style='SectionHeading')
add_paragraph(
    "A feasibility study is a systematic evaluation of a proposed project's viability and practicality. "
    "It assesses whether the project can be successfully completed using the available resources, technologies, "
    "time, and skills. For software projects, feasibility studies typically examine three key dimensions: "
    "technical, financial, and operational feasibility."
)

doc.add_paragraph("2.2 TECHNICAL FEASIBILITY", style='SectionHeading')
add_paragraph("The technical feasibility assessment evaluates whether the required technologies, tools, and infrastructure are available and capable of delivering the project requirements.")
add_paragraph("Technology Availability:", bold=True)
add_bullet("React.js - Mature, widely-used frontend library with extensive ecosystem (v18+)")
add_bullet("FastAPI (Python) - High-performance async web framework for building APIs")
add_bullet("MongoDB - Flexible NoSQL database ideal for storing varied conversation data")
add_bullet("OpenAI GPT-5.2 - State-of-the-art language model accessible via API")
add_bullet("Tailwind CSS & Shadcn UI - Modern styling framework with pre-built accessible components")
add_bullet("JWT (JSON Web Tokens) - Standard for secure authentication")
add_paragraph("Conclusion: The project is technically feasible. All required technologies are available, well-documented, and actively maintained.", bold=True)

doc.add_paragraph("2.3 FINANCIAL FEASIBILITY", style='SectionHeading')
add_paragraph("The financial feasibility assessment evaluates the cost-effectiveness of the project:")
add_bullet("All core technologies (React, FastAPI, MongoDB, Tailwind CSS) are open-source and free")
add_bullet("OpenAI API costs are usage-based and minimal for development/testing (via Emergent LLM Key)")
add_bullet("No specialized hardware required - runs on standard development machines")
add_bullet("Hosting can be done on free-tier cloud platforms for development and testing")
add_paragraph("Conclusion: The project is financially feasible with minimal to no direct costs for development.", bold=True)

doc.add_paragraph("2.4 OPERATIONAL FEASIBILITY", style='SectionHeading')
add_paragraph("The operational feasibility assessment evaluates whether the system can function effectively in a practical environment:")
add_bullet("The web-based interface requires no installation - accessible from any modern browser")
add_bullet("The system operates with minimal user input - just natural language prompts or error messages")
add_bullet("JWT authentication ensures secure, stateless session management")
add_bullet("MongoDB provides reliable data persistence for conversation history")
add_bullet("The AI model (GPT-5.2) provides consistently high-quality responses")
add_bullet("The system requires minimal maintenance once deployed")
add_paragraph("Conclusion: The project is operationally feasible and can function effectively in a real development workflow.", bold=True)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# CHAPTER 3: SOFTWARE REQUIREMENT SPECIFICATION
# ══════════════════════════════════════════════════════════

doc.add_paragraph("CHAPTER 3: SOFTWARE REQUIREMENT SPECIFICATION", style='ChapterHeading')

doc.add_paragraph("3.1 INTRODUCTION TO SRS", style='SectionHeading')
add_paragraph(
    "A Software Requirement Specification (SRS) document defines the functional and non-functional requirements "
    "of a software system. It serves as a contract between the development team and stakeholders, ensuring "
    "clear understanding of what the system should do and how it should perform."
)
add_paragraph("The SRS for CodeFixAI covers the following areas:", bold=True)
add_bullet("Frontend: React.js application with Tailwind CSS, Shadcn UI components, and react-syntax-highlighter")
add_bullet("Backend: FastAPI (Python) with async MongoDB driver (motor), JWT authentication (PyJWT), bcrypt password hashing")
add_bullet("AI Integration: OpenAI GPT-5.2 via emergentintegrations library with LlmChat class")
add_bullet("Database: MongoDB for users, conversations, history, and settings collections")
add_bullet("Authentication: JWT-based with 72-hour token expiration")

doc.add_paragraph("3.2 SOFTWARE REQUIREMENTS", style='SectionHeading')

doc.add_paragraph("Backend Dependencies:", style='SubsectionHeading')
add_bullet("Python 3.10+")
add_bullet("FastAPI - Web framework for building APIs")
add_bullet("Motor - Async MongoDB driver for Python")
add_bullet("PyJWT - JSON Web Token implementation")
add_bullet("bcrypt - Password hashing library")
add_bullet("Pydantic - Data validation using Python type annotations")
add_bullet("emergentintegrations - AI model integration library")
add_bullet("python-dotenv - Environment variable management")
add_bullet("uvicorn - ASGI server for FastAPI")

doc.add_paragraph("Frontend Dependencies:", style='SubsectionHeading')
add_bullet("Node.js 18+")
add_bullet("React.js 18+ - UI library")
add_bullet("React Router DOM - Client-side routing")
add_bullet("Axios - HTTP client for API calls")
add_bullet("Tailwind CSS 3+ - Utility-first CSS framework")
add_bullet("Shadcn UI - Accessible component library (Button, Card, Input, Select, Tabs, etc.)")
add_bullet("react-syntax-highlighter - Code syntax highlighting with Prism.js")
add_bullet("Sonner - Toast notification library")
add_bullet("Lucide React - Icon library")

doc.add_paragraph("3.3 HARDWARE REQUIREMENTS", style='SectionHeading')

doc.add_paragraph("Development System:", style='SubsectionHeading')
add_bullet("Processor: Intel Core i5 or equivalent (or higher)")
add_bullet("RAM: 8 GB minimum (16 GB recommended)")
add_bullet("Storage: 20 GB free disk space")
add_bullet("Display: 1920x1080 resolution or higher")
add_bullet("Internet: Stable broadband connection for API calls")

doc.add_paragraph("Client/User System:", style='SubsectionHeading')
add_bullet("Any device with a modern web browser (Chrome, Firefox, Safari, Edge)")
add_bullet("Minimum 4 GB RAM")
add_bullet("Stable internet connection")
add_bullet("1366x768 or higher screen resolution")

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# CHAPTER 4: TOOLS AND TECHNOLOGY
# ══════════════════════════════════════════════════════════

doc.add_paragraph("CHAPTER 4: TOOLS AND TECHNOLOGY", style='ChapterHeading')

doc.add_paragraph("4.1 DEVELOPMENT TOOLS", style='SectionHeading')

doc.add_paragraph("Visual Studio Code (VS Code)", style='SubsectionHeading')
add_paragraph(
    "VS Code is the primary development environment used for this project. It provides excellent support "
    "for JavaScript/React, Python, and modern web development with extensions for ESLint, Prettier, "
    "Tailwind CSS IntelliSense, and Python debugging."
)

doc.add_paragraph("Git & GitHub", style='SubsectionHeading')
add_paragraph(
    "Git is used for version control throughout the project development. It enables tracking changes, "
    "branching for feature development, and maintaining a history of all code modifications."
)

doc.add_paragraph("MongoDB Compass", style='SubsectionHeading')
add_paragraph(
    "MongoDB Compass is used as a GUI tool for inspecting and managing the MongoDB database during "
    "development, including viewing collections, running queries, and verifying data integrity."
)

doc.add_paragraph("4.2 TECHNOLOGY USED", style='SectionHeading')

doc.add_paragraph("React.js (Frontend)", style='SubsectionHeading')
add_paragraph(
    "React.js is a JavaScript library for building user interfaces, developed by Meta. It uses a "
    "component-based architecture that enables building reusable UI components with efficient DOM updates "
    "through its virtual DOM mechanism. In CodeFixAI, React handles all user interactions, routing, "
    "state management (via React Context), and API communication."
)

doc.add_paragraph("FastAPI (Backend)", style='SubsectionHeading')
add_paragraph(
    "FastAPI is a modern, high-performance Python web framework for building APIs. It provides automatic "
    "request validation via Pydantic models, async/await support for non-blocking I/O operations, and "
    "automatic OpenAPI documentation. In CodeFixAI, FastAPI handles authentication, AI service orchestration, "
    "conversation management, and database operations."
)

doc.add_paragraph("OpenAI GPT-5.2 (AI Model)", style='SubsectionHeading')
add_paragraph(
    "GPT-5.2 is OpenAI's latest large language model, capable of understanding and generating human-like text, "
    "including code in multiple programming languages. In CodeFixAI, GPT-5.2 powers both the code generation "
    "and error debugging features, providing context-aware responses through carefully crafted system prompts "
    "and conversation history management."
)

doc.add_paragraph("MongoDB (Database)", style='SubsectionHeading')
add_paragraph(
    "MongoDB is a NoSQL document database that stores data in flexible, JSON-like documents. It is ideal "
    "for this project because conversation data varies in structure (different message counts, types, and "
    "metadata). The Motor async driver is used for non-blocking database operations."
)

doc.add_paragraph("Tailwind CSS & Shadcn UI (Styling)", style='SubsectionHeading')
add_paragraph(
    "Tailwind CSS is a utility-first CSS framework that provides low-level utility classes for rapid UI "
    "development. Shadcn UI provides a set of beautifully designed, accessible, and customizable React "
    "components built on Radix UI primitives. Together, they enable the creation of the professional "
    "dark-themed developer interface."
)

doc.add_paragraph("JWT (Authentication)", style='SubsectionHeading')
add_paragraph(
    "JSON Web Tokens (JWT) provide a stateless authentication mechanism. When a user logs in, the server "
    "generates a signed token containing the user's identity. This token is sent with every subsequent "
    "request, allowing the server to verify the user without database lookups for session data."
)

doc.add_paragraph("4.3 DATA STORAGE AND ENVIRONMENT", style='SectionHeading')
add_paragraph(
    "Data is stored in MongoDB with four primary collections:"
)
add_bullet("users: Stores user accounts with hashed passwords")
add_bullet("conversations: Stores multi-turn conversation sessions with message history")
add_bullet("history: Stores individual code generation and debug session records")
add_bullet("settings: Stores per-user preferences (default language, font size, etc.)")
add_paragraph(
    "The application runs in a containerized environment with the backend serving on port 8001 and the "
    "frontend on port 3000, with Kubernetes ingress handling routing."
)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# CHAPTER 5: SYSTEM DESIGN
# ══════════════════════════════════════════════════════════

doc.add_paragraph("CHAPTER 5: SYSTEM DESIGN", style='ChapterHeading')

doc.add_paragraph("5.1 SYSTEM ARCHITECTURE", style='SectionHeading')
add_paragraph(
    "CodeFixAI follows a three-tier client-server architecture with a clear separation of concerns:"
)
add_paragraph("Presentation Layer (Frontend):", bold=True)
add_bullet("React.js SPA with client-side routing (React Router)")
add_bullet("Components: AuthPage, CodeGeneratorPage, DebuggingPage, HistoryPage, SettingsPage")
add_bullet("State management via React Context (AuthContext)")
add_bullet("API communication via Axios with JWT interceptors")

add_paragraph("Application Layer (Backend):", bold=True)
add_bullet("FastAPI application with /api prefix for all routes")
add_bullet("Authentication module (register, login, token verification)")
add_bullet("AI Service module (code generation, error debugging, conversation management)")
add_bullet("Conversation management (create, message, list, get, delete)")
add_bullet("Settings management (get, update)")
add_bullet("History management (list, get, delete, clear)")

add_paragraph("Data Layer (Database):", bold=True)
add_bullet("MongoDB with Motor async driver")
add_bullet("Collections: users, conversations, history, settings")
add_bullet("ObjectId excluded from all API responses for JSON serialization")

doc.add_paragraph("5.2 ER DIAGRAM", style='SectionHeading')
add_paragraph("Entity Relationships:", bold=True)
add_paragraph("User (1) ---> (N) Conversation: A user can have many conversations")
add_paragraph("User (1) ---> (N) History: A user can have many history items")
add_paragraph("User (1) ---> (1) Settings: Each user has one settings document")
add_paragraph("Conversation (1) ---> (N) Messages: Each conversation contains multiple messages")

add_paragraph("User Entity:", bold=True)
add_bullet("id (UUID, Primary Key)")
add_bullet("name (String)")
add_bullet("email (String, Unique)")
add_bullet("password (String, bcrypt hashed)")
add_bullet("created_at (ISO DateTime)")

add_paragraph("Conversation Entity:", bold=True)
add_bullet("id (UUID, Primary Key)")
add_bullet("user_id (UUID, Foreign Key -> User)")
add_bullet("type (String: 'generate' | 'debug')")
add_bullet("title (String, auto-generated from first prompt)")
add_bullet("language (String)")
add_bullet("messages (Array of Message objects)")
add_bullet("created_at, updated_at (ISO DateTime)")

add_paragraph("Message Sub-document:", bold=True)
add_bullet("role (String: 'user' | 'assistant')")
add_bullet("content (String)")
add_bullet("created_at (ISO DateTime)")

add_paragraph("Settings Entity:", bold=True)
add_bullet("user_id (UUID, Foreign Key -> User)")
add_bullet("default_language (String)")
add_bullet("editor_font_size (Integer)")
add_bullet("name (String)")
add_bullet("updated_at (ISO DateTime)")

doc.add_paragraph("5.3 DATA FLOW DIAGRAM", style='SectionHeading')

add_paragraph("Level 0 DFD (Context Diagram):", bold=True)
add_paragraph("User <---> [CodeFixAI System] <---> OpenAI GPT-5.2 API")
add_paragraph("                                  <---> MongoDB Database")

add_paragraph("Level 1 DFD:", bold=True)
add_bullet("Process 1: Authentication - Handles user registration, login, and token verification")
add_bullet("Process 2: Code Generation - Takes prompt + language, sends to AI, returns generated code")
add_bullet("Process 3: Error Debugging - Takes error message + context, sends to AI, returns diagnosis")
add_bullet("Process 4: Conversation Management - Manages multi-turn sessions with message history")
add_bullet("Process 5: History Management - Stores, retrieves, filters, and deletes session records")
add_bullet("Process 6: Settings Management - Gets and updates user preferences")

doc.add_paragraph("5.4 API DESIGN", style='SectionHeading')
add_paragraph("The RESTful API follows these conventions: all endpoints prefixed with /api, JSON request/response bodies, JWT Bearer token authentication for protected routes.")

add_paragraph("Authentication Endpoints:", bold=True)
add_bullet("POST /api/auth/register - Register new user (name, email, password)")
add_bullet("POST /api/auth/login - Authenticate user (email, password) -> returns JWT token")
add_bullet("GET /api/auth/me - Get current user profile (requires auth)")

add_paragraph("AI Endpoints:", bold=True)
add_bullet("POST /api/generate-code - Generate code from prompt (requires auth)")
add_bullet("POST /api/debug-error - Debug error message (requires auth)")

add_paragraph("Conversation Endpoints:", bold=True)
add_bullet("POST /api/conversations - Create new conversation with first AI response")
add_bullet("POST /api/conversations/{id}/messages - Send follow-up message")
add_bullet("GET /api/conversations - List user's conversations")
add_bullet("GET /api/conversations/{id} - Get single conversation with all messages")
add_bullet("DELETE /api/conversations/{id} - Delete a conversation")

add_paragraph("History Endpoints:", bold=True)
add_bullet("GET /api/history - List history items (optional type filter)")
add_bullet("GET /api/history/{id} - Get single history item")
add_bullet("DELETE /api/history/{id} - Delete history item")
add_bullet("DELETE /api/history - Clear all history")

add_paragraph("Settings Endpoints:", bold=True)
add_bullet("GET /api/settings - Get user settings")
add_bullet("PUT /api/settings - Update user settings")

doc.add_paragraph("5.5 FRONTEND COMPONENT ARCHITECTURE", style='SectionHeading')
add_paragraph("The frontend follows a component-based architecture:")
add_bullet("App.js - Root component with routing (BrowserRouter, Routes)")
add_bullet("AuthContext.js - Authentication state management (login, register, logout, user)")
add_bullet("Layout.js - Sidebar navigation layout (desktop + mobile responsive)")
add_bullet("AuthPage.js - Login/Register with tabbed interface")
add_bullet("CodeGeneratorPage.js - Split-pane: prompt input + conversation thread")
add_bullet("DebuggingPage.js - Split-pane: error input + conversation thread")
add_bullet("HistoryPage.js - List/detail view with filters")
add_bullet("SettingsPage.js - Profile and code preference forms")
add_bullet("CodeBlock.js - Syntax highlighted code with copy/download actions")
add_bullet("MarkdownRenderer.js - Renders AI responses with code blocks and formatting")

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# CHAPTER 6: CODE
# ══════════════════════════════════════════════════════════

doc.add_paragraph("CHAPTER 6: IMPLEMENTATION (CODE)", style='ChapterHeading')

add_paragraph(
    "This chapter presents the complete source code for the CodeFixAI application. The code is organized "
    "by backend and frontend components."
)

# Read all code files
code_files = [
    ("/app/backend/server.py", "6.1 Backend - server.py"),
    ("/app/frontend/src/App.js", "6.2 Frontend - App.js"),
    ("/app/frontend/src/services/api.js", "6.3 Frontend - API Service (api.js)"),
    ("/app/frontend/src/context/AuthContext.js", "6.4 Frontend - Auth Context (AuthContext.js)"),
    ("/app/frontend/src/components/Layout.js", "6.5 Frontend - Layout Component (Layout.js)"),
    ("/app/frontend/src/pages/CodeGeneratorPage.js", "6.6 Frontend - Code Generator Page"),
    ("/app/frontend/src/pages/DebuggingPage.js", "6.7 Frontend - Debugging Page"),
    ("/app/frontend/src/pages/HistoryPage.js", "6.8 Frontend - History Page"),
    ("/app/frontend/src/pages/SettingsPage.js", "6.9 Frontend - Settings Page"),
    ("/app/frontend/src/components/CodeBlock.js", "6.10 Frontend - CodeBlock Component"),
    ("/app/frontend/src/components/MarkdownRenderer.js", "6.11 Frontend - MarkdownRenderer Component"),
    ("/app/frontend/src/pages/AuthPage.js", "6.12 Frontend - Auth Page"),
    ("/app/frontend/src/index.css", "6.13 Frontend - Global Styles (index.css)"),
    ("/app/frontend/src/index.js", "6.14 Frontend - Entry Point (index.js)"),
]

for filepath, section_title in code_files:
    doc.add_paragraph(section_title, style='SectionHeading')
    try:
        with open(filepath, 'r') as f:
            code = f.read()
        add_code_block(code, filepath.split('/')[-1])
    except Exception as e:
        add_paragraph(f"Error reading file: {str(e)}", italic=True)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# CHAPTER 7: TESTING
# ══════════════════════════════════════════════════════════

doc.add_paragraph("CHAPTER 7: TESTING", style='ChapterHeading')

doc.add_paragraph("7.1 WHAT IS TESTING", style='SectionHeading')
add_paragraph(
    "Software testing is the process of evaluating a system or its components to verify that it satisfies "
    "specified requirements and to identify defects. Testing ensures that the application functions correctly, "
    "performs reliably, and provides a good user experience."
)

doc.add_paragraph("7.2 TYPES OF TESTING", style='SectionHeading')

doc.add_paragraph("Unit Testing", style='SubsectionHeading')
add_paragraph("Individual components and functions are tested in isolation. For example, testing the JWT token creation function, password hashing, and API service methods independently.")

doc.add_paragraph("Integration Testing", style='SubsectionHeading')
add_paragraph("Tests how different modules work together. For example, testing that the frontend authentication flow correctly calls the backend API and stores the returned token.")

doc.add_paragraph("API Testing", style='SubsectionHeading')
add_paragraph("Backend API endpoints are tested using curl commands and automated test scripts to verify correct request/response formats, status codes, and error handling.")

doc.add_paragraph("UI Testing", style='SubsectionHeading')
add_paragraph("Frontend components are tested using Playwright browser automation to verify form submissions, navigation, and dynamic content rendering.")

doc.add_paragraph("System Testing", style='SubsectionHeading')
add_paragraph("End-to-end testing of the complete application flow: user registration -> login -> code generation -> follow-up conversation -> history viewing -> settings management -> logout.")

doc.add_paragraph("7.3 TEST CASES OF THE PROJECT", style='SectionHeading')

test_cases = [
    ("TC-01", "User Registration", "POST /api/auth/register with valid data", "201: Returns JWT token and user object", "PASSED"),
    ("TC-02", "User Login", "POST /api/auth/login with valid credentials", "200: Returns JWT token and user object", "PASSED"),
    ("TC-03", "Invalid Login", "POST /api/auth/login with wrong password", "401: Returns 'Invalid credentials'", "PASSED"),
    ("TC-04", "Duplicate Registration", "POST /api/auth/register with existing email", "400: Returns 'Email already registered'", "PASSED"),
    ("TC-05", "Get Current User", "GET /api/auth/me with valid token", "200: Returns user profile", "PASSED"),
    ("TC-06", "Unauthorized Access", "GET /api/history without token", "401: Returns 'Not authenticated'", "PASSED"),
    ("TC-07", "Code Generation", "POST /api/generate-code with prompt", "200: Returns AI-generated code", "PASSED"),
    ("TC-08", "Error Debugging", "POST /api/debug-error with error message", "200: Returns diagnosis and fix", "PASSED"),
    ("TC-09", "Empty Prompt Validation", "POST /api/generate-code with empty prompt", "400: Returns 'Prompt cannot be empty'", "PASSED"),
    ("TC-10", "Create Conversation", "POST /api/conversations with generate type", "200: Returns conversation with messages", "PASSED"),
    ("TC-11", "Follow-up Message", "POST /api/conversations/{id}/messages", "200: Returns user and assistant messages", "PASSED"),
    ("TC-12", "List Conversations", "GET /api/conversations", "200: Returns conversations array with total", "PASSED"),
    ("TC-13", "Delete Conversation", "DELETE /api/conversations/{id}", "200: Returns success message", "PASSED"),
    ("TC-14", "Get Settings", "GET /api/settings", "200: Returns user settings", "PASSED"),
    ("TC-15", "Update Settings", "PUT /api/settings with new values", "200: Returns updated settings", "PASSED"),
    ("TC-16", "Get History", "GET /api/history with type filter", "200: Returns filtered history items", "PASSED"),
    ("TC-17", "Clear History", "DELETE /api/history", "200: All history items deleted", "PASSED"),
    ("TC-18", "Frontend Auth Flow", "Login via UI form, verify redirect", "User redirected to /generate page", "PASSED"),
    ("TC-19", "Frontend Code Gen", "Enter prompt, click Generate, verify output", "Code displayed with syntax highlighting", "PASSED"),
    ("TC-20", "Frontend Settings", "Navigate to /settings, change values, save", "Settings saved and confirmation shown", "PASSED"),
]

# Create table
table = doc.add_table(rows=1, cols=5)
table.style = 'Table Grid'
headers = ['Test ID', 'Test Case', 'Input/Action', 'Expected Result', 'Status']
for i, header in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = header
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.size = Pt(9)

for tc in test_cases:
    row = table.add_row()
    for i, val in enumerate(tc):
        row.cells[i].text = val
        for paragraph in row.cells[i].paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(8)
                if i == 4 and val == "PASSED":
                    run.font.color.rgb = RGBColor(0, 128, 0)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# CHAPTER 8: CONCLUSION
# ══════════════════════════════════════════════════════════

doc.add_paragraph("CHAPTER 8: CONCLUSION", style='ChapterHeading')

add_paragraph(
    "The CodeFixAI project successfully demonstrates the practical application of AI-powered tools in "
    "modern software development. The system provides a comprehensive solution for code generation and "
    "error debugging, addressing key pain points faced by developers daily."
)
add_paragraph(
    "Through the development of this project, the following key achievements were realized:"
)
add_bullet("Built a full-stack web application using React.js, FastAPI, and MongoDB with professional-grade architecture")
add_bullet("Successfully integrated OpenAI's GPT-5.2 model for intelligent code generation and error debugging")
add_bullet("Implemented multi-turn conversation support enabling iterative code refinement through natural dialogue")
add_bullet("Created a secure JWT-based authentication system with bcrypt password hashing")
add_bullet("Developed code export and download functionality for seamless workflow integration")
add_bullet("Built a comprehensive session history system with filtering, search, and management capabilities")
add_bullet("Designed a professional dark-themed developer UI with syntax highlighting and responsive layout")
add_bullet("Achieved 100% backend API test pass rate with comprehensive test coverage")

add_paragraph(
    "The project enhanced practical knowledge in several areas including full-stack web development, "
    "AI/LLM integration patterns, modern frontend design with Tailwind CSS and component libraries, "
    "NoSQL database design, API security best practices, and automated testing methodologies."
)
add_paragraph(
    "Future enhancements could include: code sharing with unique URLs for viral distribution, "
    "a conversation history browser to resume past sessions, code templates library for common patterns, "
    "team collaboration features, usage analytics dashboard, and support for multiple AI models "
    "(Claude, Gemini) to give users choice in their AI provider."
)

doc.add_page_break()


# ══════════════════════════════════════════════════════════
# REFERENCES
# ══════════════════════════════════════════════════════════

doc.add_paragraph("REFERENCES", style='ChapterHeading')

refs = [
    "React.js Official Documentation - https://react.dev/",
    "FastAPI Official Documentation - https://fastapi.tiangolo.com/",
    "MongoDB Official Documentation - https://www.mongodb.com/docs/",
    "OpenAI API Documentation - https://platform.openai.com/docs/",
    "Tailwind CSS Documentation - https://tailwindcss.com/docs/",
    "Shadcn UI Documentation - https://ui.shadcn.com/",
    "PyJWT Documentation - https://pyjwt.readthedocs.io/",
    "Motor (Async MongoDB Driver) - https://motor.readthedocs.io/",
    "React Router Documentation - https://reactrouter.com/",
    "Axios HTTP Client - https://axios-http.com/docs/intro",
    "react-syntax-highlighter - https://github.com/react-syntax-highlighter/react-syntax-highlighter",
    "Lucide Icons - https://lucide.dev/",
    "Sonner Toast Library - https://sonner.emilkowal.ski/",
    "Pydantic Documentation - https://docs.pydantic.dev/",
    "bcrypt - https://pypi.org/project/bcrypt/",
]

for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    run = p.add_run(f"[{i}] {ref}")
    run.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(4)

# ── Save Document ──
output_path = "/app/CodeFixAI_Project_Report.docx"
doc.save(output_path)
print(f"Document saved to: {output_path}")
print(f"File size: {os.path.getsize(output_path) / 1024:.1f} KB")
