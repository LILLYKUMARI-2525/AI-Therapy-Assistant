"""Generate practice questions PDF for all therapy agent and domain combinations."""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER

# Therapy Agents and Domains
AGENTS = {
    "supportive": "Supportive Companion",
    "cbt": "CBT Guide", 
    "mindfulness": "Mindfulness Coach",
    "person_centered": "Person-Centered Listener"
}

DOMAINS = {
    "therapy": "Therapy",
    "education": "Education",
    "law": "Law (Ethical Support)",
    "decision_making": "Decision Making"
}

# Practice questions for each agent-domain combination
QUESTIONS = {
    ("supportive", "therapy"): [
        "I'm feeling really lonely and don't know what to do.",
        "I had a bad day at work and feel overwhelmed.",
        "I'm struggling with self-confidence lately.",
        "I feel like nobody understands what I'm going through.",
        "I'm having trouble sleeping because of my worries.",
        "I feel guilty about something that happened in the past.",
        "I'm not sure if I'm making the right life choices.",
        "I feel anxious about social situations.",
        "I'm dealing with a difficult family situation.",
        "I feel like I've lost my motivation for everything."
    ],
    ("supportive", "education"): [
        "I'm stressed about my upcoming exams.",
        "I feel like I'm not smart enough for my classes.",
        "I'm overwhelmed by my coursework and deadlines.",
        "I'm afraid of failing my courses.",
        "I'm struggling with time management for studying.",
        "I feel pressure from my family about my grades.",
        "I'm not sure if I chose the right major.",
        "I'm anxious about presenting in front of my class.",
        "I feel like I'm falling behind my peers.",
        "I'm having trouble concentrating on my studies."
    ],
    ("supportive", "law"): [
        "I'm facing an ethical dilemma in my legal studies.",
        "I feel conflicted about a case I'm studying.",
        "I'm worried about making the right ethical choice.",
        "I feel overwhelmed by legal ethics requirements.",
        "I'm struggling with moral ambiguity in a situation.",
        "I need help thinking through an ethical decision.",
        "I feel uncertain about the right course of action.",
        "I'm dealing with conflicting values in a legal context.",
        "I need support processing an ethical challenge.",
        "I feel torn between different ethical obligations."
    ],
    ("supportive", "decision_making"): [
        "I can't decide between two job offers.",
        "I'm struggling to make an important life decision.",
        "I feel paralyzed by too many choices.",
        "I'm afraid of making the wrong decision.",
        "I need help weighing my options for a big change.",
        "I'm second-guessing a decision I already made.",
        "I feel uncertain about my future path.",
        "I'm struggling with a relationship decision.",
        "I need clarity on a career choice.",
        "I feel overwhelmed by an upcoming decision."
    ],
    ("cbt", "therapy"): [
        "I keep having negative thoughts about myself.",
        "I'm caught in a cycle of overthinking.",
        "I have automatic negative thoughts I can't control.",
        "I'm catastrophizing about everything.",
        "I'm stuck in negative thought patterns.",
        "I'm having cognitive distortions about my abilities.",
        "I can't stop thinking about my past mistakes.",
        "I'm engaging in all-or-nothing thinking.",
        "I'm mind reading and assuming the worst.",
        "I'm struggling with negative self-talk."
    ],
    ("cbt", "education"): [
        "I think I'm going to fail no matter how hard I study.",
        "I believe I'm not smart enough for this subject.",
        "I'm convinced I'll never understand this material.",
        "I have thoughts that I don't belong in this program.",
        "I'm catastrophizing about my academic performance.",
        "I think everyone else is smarter than me.",
        "I believe one bad grade defines my worth.",
        "I'm having thoughts that I'll never graduate.",
        "I think I'm incapable of learning this.",
        "I'm engaging in negative thinking about my abilities."
    ],
    ("cbt", "law"): [
        "I'm having negative thoughts about my ethical judgment.",
        "I think I'll make the wrong ethical decision.",
        "I'm catastrophizing about the consequences of my choices.",
        "I believe I'm not capable of handling ethical dilemmas.",
        "I'm stuck in negative thinking about legal ethics.",
        "I think I'm not ethical enough for this profession.",
        "I'm having thoughts that I'll fail ethically.",
        "I believe I can't handle moral complexity.",
        "I'm engaging in all-or-nothing thinking about ethics.",
        "I think I'm not cut out for ethical decision-making."
    ],
    ("cbt", "decision_making"): [
        "I think I'll regret whatever decision I make.",
        "I'm convinced I always make bad choices.",
        "I'm catastrophizing about the consequences of my decision.",
        "I believe I'm incapable of making good decisions.",
        "I'm stuck in negative thought patterns about choices.",
        "I think I'll never be able to decide.",
        "I believe any decision I make will be wrong.",
        "I'm having thoughts that I'm not decisive enough.",
        "I think I'm paralyzed by my own thoughts.",
        "I'm engaging in negative self-talk about my decision-making."
    ],
    ("mindfulness", "therapy"): [
        "I can't stop my racing thoughts.",
        "I'm feeling disconnected from the present moment.",
        "I'm overwhelmed by my emotions.",
        "I need help grounding myself right now.",
        "I'm feeling scattered and unfocused.",
        "I need to find some peace in the moment.",
        "I'm struggling to stay present.",
        "I feel like I'm always rushing.",
        "I need help with my breathing and relaxation.",
        "I'm feeling anxious and need to center myself."
    ],
    ("mindfulness", "education"): [
        "I can't focus during my lectures.",
        "I'm feeling overwhelmed by exam stress.",
        "I need help staying present while studying.",
        "I'm anxious about my performance.",
        "I need to ground myself before a presentation.",
        "I'm feeling scattered with all my assignments.",
        "I need help managing test anxiety.",
        "I'm struggling to concentrate on my work.",
        "I need mindfulness techniques for studying.",
        "I'm feeling stressed about deadlines."
    ],
    ("mindfulness", "law"): [
        "I need to stay calm during ethical deliberations.",
        "I'm feeling overwhelmed by legal complexity.",
        "I need help staying present with difficult cases.",
        "I'm anxious about making ethical decisions.",
        "I need to ground myself before legal work.",
        "I'm feeling scattered with multiple ethical considerations.",
        "I need mindfulness for ethical clarity.",
        "I'm struggling to stay focused on moral reasoning.",
        "I need help staying calm under pressure.",
        "I'm feeling overwhelmed by legal responsibilities."
    ],
    ("mindfulness", "decision_making"): [
        "I need to clear my mind to make a decision.",
        "I'm feeling overwhelmed by my options.",
        "I need help staying present with my choices.",
        "I'm anxious about making the wrong choice.",
        "I need to ground myself before deciding.",
        "I'm feeling scattered with too many possibilities.",
        "I need mindfulness for decision clarity.",
        "I'm struggling to focus on what matters.",
        "I need help calming my decision anxiety.",
        "I'm feeling paralyzed by overthinking."
    ],
    ("person_centered", "therapy"): [
        "I feel like I need to be heard without judgment.",
        "I want to explore my feelings at my own pace.",
        "I need someone to understand my perspective.",
        "I feel like my experiences are valid.",
        "I want to process my emotions without advice.",
        "I feel like I have the answers within me.",
        "I need space to explore my thoughts.",
        "I want to feel understood and accepted.",
        "I feel like I need unconditional support.",
        "I want to explore my own inner wisdom."
    ],
    ("person_centered", "education"): [
        "I feel like I need support in my learning journey.",
        "I want to explore my academic challenges my way.",
        "I need someone to understand my educational struggles.",
        "I feel like my learning style is valid.",
        "I want to process my school experiences freely.",
        "I feel like I have the capacity to learn.",
        "I need space to explore my academic identity.",
        "I want to feel understood in my educational path.",
        "I feel like I need support without pressure.",
        "I want to explore my own learning potential."
    ],
    ("person_centered", "law"): [
        "I feel like I need to explore my ethical values.",
        "I want to process legal dilemmas at my own pace.",
        "I need someone to understand my moral perspective.",
        "I feel like my ethical reasoning is valid.",
        "I want to explore my legal identity freely.",
        "I feel like I have inner ethical wisdom.",
        "I need space to explore my values.",
        "I want to feel understood in my legal journey.",
        "I feel like I need support in ethical exploration.",
        "I want to explore my own moral compass."
    ],
    ("person_centered", "decision_making"): [
        "I feel like I need to explore my decision values.",
        "I want to process my choices at my own pace.",
        "I need someone to understand my perspective.",
        "I feel like my decision-making style is valid.",
        "I want to explore my options freely.",
        "I feel like I have inner wisdom about choices.",
        "I need space to explore my decision process.",
        "I want to feel understood in my decision journey.",
        "I feel like I need support without direction.",
        "I want to explore my own decision-making capacity."
    ]
}

def create_pdf():
    """Generate PDF with practice questions for all agent-domain combinations."""
    doc = SimpleDocTemplate(
        "AI_Therapy_Assistant_Practice_Questions.pdf",
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='#6366f1',
        alignment=TA_CENTER,
        spaceAfter=30
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='#22d3ee',
        spaceAfter=12
    )
    
    normal_style = styles['Normal']
    normal_style.fontSize = 11
    normal_style.leading = 16
    
    content = []
    
    # Title
    content.append(Paragraph("AI Therapy Assistant - Practice Questions", title_style))
    content.append(Spacer(1, 0.2*inch))
    content.append(Paragraph(
        "10 practice questions for each therapy agent and domain combination. "
        "Use these to test your AI Therapy Assistant with different scenarios.",
        normal_style
    ))
    content.append(Spacer(1, 0.3*inch))
    
    # Generate questions for each combination
    for (agent_key, domain_key), questions in QUESTIONS.items():
        agent_name = AGENTS[agent_key]
        domain_name = DOMAINS[domain_key]
        
        content.append(Paragraph(f"{agent_name} + {domain_name}", heading_style))
        
        for i, question in enumerate(questions, 1):
            content.append(Paragraph(f"{i}. {question}", normal_style))
        
        content.append(Spacer(1, 0.2*inch))
    
    # Voice tone options
    content.append(PageBreak())
    content.append(Paragraph("Voice Tone Options", heading_style))
    content.append(Spacer(1, 0.1*inch))
    
    voice_tones = [
        "Calm: Normal, relaxed state",
        "Trembling: Nervous, anxious, scared",
        "Flat: Low energy, sad, depressed",
        "Loud: Intense, angry, frustrated",
        "Hesitant: Uncertain, unsure, anxious"
    ]
    
    for tone in voice_tones:
        content.append(Paragraph(f"• {tone}", normal_style))
    
    content.append(Spacer(1, 0.3*inch))
    content.append(Paragraph(
        "Instructions: Select a therapy agent and domain, then enter each question "
        "with an appropriate voice tone to test the AI's responses.",
        normal_style
    ))
    
    doc.build(content)
    print("PDF generated: AI_Therapy_Assistant_Practice_Questions.pdf")

if __name__ == "__main__":
    create_pdf()
