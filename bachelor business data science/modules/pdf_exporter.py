"""
Module d'export PDF pour les exercices et cours
Utilise ReportLab pour générer des PDFs formatés
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib import colors
from datetime import datetime
from io import BytesIO
from typing import List, Dict


class PDFExporter:
    """Classe pour exporter des exercices et cours en PDF"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Configure des styles personnalisés"""
        
        # Style pour le titre principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Style pour les sous-titres
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#764ba2'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Style pour le texte normal
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=12
        ))
        
        # Style pour les questions
        self.styles.add(ParagraphStyle(
            name='Question',
            parent=self.styles['BodyText'],
            fontSize=12,
            fontName='Helvetica-Bold',
            spaceAfter=10,
            textColor=colors.HexColor('#333333')
        ))
        
        # Style pour les réponses
        self.styles.add(ParagraphStyle(
            name='Answer',
            parent=self.styles['BodyText'],
            fontSize=11,
            leftIndent=20,
            spaceAfter=10,
            textColor=colors.HexColor('#555555')
        ))
    
    def export_exercises_pdf(self, exercises: List[Dict], course_info: Dict = None) -> BytesIO:
        """
        Exporte une liste d'exercices en PDF
        
        Args:
            exercises: Liste des exercices
            course_info: Informations sur le cours (optionnel)
        
        Returns:
            BytesIO contenant le PDF
        """
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=inch, bottomMargin=inch)
        story = []
        
        # En-tête du document
        title = course_info.get('title', 'Exercices') if course_info else 'Exercices'
        story.append(Paragraph(title, self.styles['CustomTitle']))
        story.append(Spacer(1, 0.2*inch))
        
        # Informations du cours
        if course_info:
            info_data = [
                ['Matière:', course_info.get('subject', 'N/A')],
                ['Niveau:', course_info.get('level', 'N/A')],
                ['Professeur:', course_info.get('prof_name', 'N/A')],
                ['Date:', datetime.now().strftime('%d/%m/%Y')]
            ]
            
            info_table = Table(info_data, colWidths=[2*inch, 4*inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f2f6')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            
            story.append(info_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Ajouter chaque exercice
        for i, exercise in enumerate(exercises, 1):
            # Titre de l'exercice
            ex_title = f"Exercice {i} : {exercise.get('title', 'Sans titre')}"
            story.append(Paragraph(ex_title, self.styles['CustomHeading']))
            
            # Métadonnées
            meta_text = f"<b>Type:</b> {exercise.get('exercise_type', 'N/A')} | <b>Difficulté:</b> {exercise.get('difficulty', 'N/A')}"
            story.append(Paragraph(meta_text, self.styles['CustomBody']))
            story.append(Spacer(1, 0.1*inch))
            
            # Question
            question = exercise.get('question', 'Pas de question')
            story.append(Paragraph("<b>Question :</b>", self.styles['Question']))
            story.append(Paragraph(self._clean_text(question), self.styles['CustomBody']))
            story.append(Spacer(1, 0.1*inch))
            
            # Options (si QCM)
            options = exercise.get('options', '')
            if options and isinstance(options, str):
                story.append(Paragraph("<b>Options :</b>", self.styles['Question']))
                for option in options.split('\n'):
                    if option.strip():
                        story.append(Paragraph(f"• {self._clean_text(option)}", self.styles['Answer']))
                story.append(Spacer(1, 0.1*inch))
            
            # Solution
            solution = exercise.get('solution', '')
            if solution:
                story.append(Paragraph("<b>Solution :</b>", self.styles['Question']))
                story.append(Paragraph(self._clean_text(solution), self.styles['Answer']))
                story.append(Spacer(1, 0.1*inch))
            
            # Explication
            explanation = exercise.get('explanation', '')
            if explanation:
                story.append(Paragraph("<b>Explication :</b>", self.styles['Question']))
                story.append(Paragraph(self._clean_text(explanation), self.styles['CustomBody']))
            
            # Séparateur entre exercices
            if i < len(exercises):
                story.append(Spacer(1, 0.3*inch))
                story.append(Paragraph("─" * 80, self.styles['CustomBody']))
                story.append(Spacer(1, 0.2*inch))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        footer_text = f"Document généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')} - UCO Data Science Hub"
        story.append(Paragraph(footer_text, self.styles['Normal']))
        
        # Générer le PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def export_course_pdf(self, course: Dict) -> BytesIO:
        """
        Exporte un cours en PDF
        
        Args:
            course: Dictionnaire contenant les infos du cours
        
        Returns:
            BytesIO contenant le PDF
        """
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=inch, bottomMargin=inch)
        story = []
        
        # Titre
        title = course.get('title', 'Cours')
        story.append(Paragraph(title, self.styles['CustomTitle']))
        story.append(Spacer(1, 0.2*inch))
        
        # Informations
        info_data = [
            ['Matière:', course.get('subject', 'N/A')],
            ['Niveau:', course.get('level', 'N/A')],
            ['Professeur:', course.get('prof_name', 'N/A')],
            ['Mots-clés:', course.get('keywords', 'N/A')],
            ['Date:', course.get('created_at', 'N/A')[:10]]
        ]
        
        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f2f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Contenu
        story.append(Paragraph("Contenu du Cours", self.styles['CustomHeading']))
        story.append(Spacer(1, 0.1*inch))
        
        content = course.get('content', 'Pas de contenu')
        # Découper le contenu en paragraphes
        paragraphs = content.split('\n\n')
        for para in paragraphs:
            if para.strip():
                story.append(Paragraph(self._clean_text(para), self.styles['CustomBody']))
                story.append(Spacer(1, 0.1*inch))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        footer_text = f"Document généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')} - UCO Data Science Hub"
        story.append(Paragraph(footer_text, self.styles['Normal']))
        
        # Générer le PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def _clean_text(self, text: str) -> str:
        """Nettoie le texte pour éviter les erreurs de parsing XML"""
        if not text:
            return ""
        
        # Remplacer les caractères spéciaux
        replacements = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&apos;'
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text


# Fonctions helper pour Streamlit

def create_exercises_pdf_download(exercises: List[Dict], course_info: Dict = None, filename: str = "exercices.pdf"):
    """
    Crée un bouton de téléchargement PDF pour des exercices
    
    Args:
        exercises: Liste des exercices
        course_info: Infos du cours
        filename: Nom du fichier
    
    Returns:
        Tuple (pdf_buffer, filename)
    """
    exporter = PDFExporter()
    pdf_buffer = exporter.export_exercises_pdf(exercises, course_info)
    return pdf_buffer, filename


def create_course_pdf_download(course: Dict, filename: str = "cours.pdf"):
    """
    Crée un bouton de téléchargement PDF pour un cours
    
    Args:
        course: Dictionnaire du cours
        filename: Nom du fichier
    
    Returns:
        Tuple (pdf_buffer, filename)
    """
    exporter = PDFExporter()
    pdf_buffer = exporter.export_course_pdf(course)
    return pdf_buffer, filename
