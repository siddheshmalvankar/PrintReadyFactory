"""CSV Intake Agent - Validates and normalizes CSV input"""

import re
from typing import Optional
from dataclasses import replace
from src.agents.base_agent import BaseAgent, AgentResult
from src.models import (
    CSVRecord, JobDefinition, Grade, Topic, PDFType,
    ContentLength, FontSize, DifficultyLevel, Language, Theme, PipelineState
)


class CSVIntakeAgent(BaseAgent):
    """Validates and normalizes CSV records into JobDefinitions"""
    
    # Comprehensive grade normalization mapping
    GRADE_MAPPING = {
        # Pre-K variants
        "pre-k": Grade.PRE_K,
        "prek": Grade.PRE_K,
        "pre k": Grade.PRE_K,
        "preschool": Grade.PRE_K,
        
        # Kindergarten variants
        "kg": Grade.KG,
        "kindergarten": Grade.KG,
        
        # Grade 1
        "grade 1": Grade.GRADE_1,
        "grade1": Grade.GRADE_1,
        "grade-1": Grade.GRADE_1,
        "1st": Grade.GRADE_1,
        "1": Grade.GRADE_1,
        
        # Grade 2
        "grade 2": Grade.GRADE_2,
        "grade2": Grade.GRADE_2,
        "grade-2": Grade.GRADE_2,
        "2nd": Grade.GRADE_2,
        "2": Grade.GRADE_2,
        
        # Grade 3
        "grade 3": Grade.GRADE_3,
        "grade3": Grade.GRADE_3,
        "grade-3": Grade.GRADE_3,
        "3rd": Grade.GRADE_3,
        "3": Grade.GRADE_3,
        
        # Grade 4
        "grade 4": Grade.GRADE_4,
        "grade4": Grade.GRADE_4,
        "grade-4": Grade.GRADE_4,
        "4th": Grade.GRADE_4,
        "4": Grade.GRADE_4,
        
        # Grade 5
        "grade 5": Grade.GRADE_5,
        "grade5": Grade.GRADE_5,
        "grade-5": Grade.GRADE_5,
        "5th": Grade.GRADE_5,
        "5": Grade.GRADE_5,
        
        # Grade 6
        "grade 6": Grade.GRADE_6,
        "grade6": Grade.GRADE_6,
        "grade-6": Grade.GRADE_6,
        "6th": Grade.GRADE_6,
        "6": Grade.GRADE_6,
        
        # Grade 7
        "grade 7": Grade.GRADE_7,
        "grade7": Grade.GRADE_7,
        "grade-7": Grade.GRADE_7,
        "7th": Grade.GRADE_7,
        "7": Grade.GRADE_7,
        
        # Grade 8
        "grade 8": Grade.GRADE_8,
        "grade8": Grade.GRADE_8,
        "grade-8": Grade.GRADE_8,
        "8th": Grade.GRADE_8,
        "8": Grade.GRADE_8,
        
        # Grade 9
        "grade 9": Grade.GRADE_9,
        "grade9": Grade.GRADE_9,
        "grade-9": Grade.GRADE_9,
        "9th": Grade.GRADE_9,
        "9": Grade.GRADE_9,
        
        # Grade 10
        "grade 10": Grade.GRADE_10,
        "grade10": Grade.GRADE_10,
        "grade-10": Grade.GRADE_10,
        "10th": Grade.GRADE_10,
        "10": Grade.GRADE_10,
    }
    
    # Topic normalization mapping
    TOPIC_MAPPING = {
        "essay": Topic.ESSAY,
        "book summary": Topic.BOOK_SUMMARY,
        "book-summary": Topic.BOOK_SUMMARY,
        "booksummary": Topic.BOOK_SUMMARY,
        "passage": Topic.PASSAGE_WRITING,
        "passage writing": Topic.PASSAGE_WRITING,
        "passage-writing": Topic.PASSAGE_WRITING,
        "short story": Topic.SHORT_STORY,
        "short-story": Topic.SHORT_STORY,
        "shortstory": Topic.SHORT_STORY,
        "story": Topic.SHORT_STORY,
        "subject": Topic.SUBJECT_TOPIC,
        "subject topic": Topic.SUBJECT_TOPIC,
        "subject-topic": Topic.SUBJECT_TOPIC,
        "poem": Topic.POEM,
        "poetry": Topic.POEM,
        "letter": Topic.LETTER_WRITING,
        "letter writing": Topic.LETTER_WRITING,
        "letter-writing": Topic.LETTER_WRITING,
        "reading": Topic.READING_COMPREHENSION,
        "reading comprehension": Topic.READING_COMPREHENSION,
        "reading-comprehension": Topic.READING_COMPREHENSION,
        "biography": Topic.BIOGRAPHY,
        "bio": Topic.BIOGRAPHY,
        "life story": Topic.BIOGRAPHY,
        "sketch": Topic.SKETCH,
        "drawing": Topic.SKETCH,
        "draw": Topic.SKETCH,
        "topic sketch": Topic.SKETCH,
        "sketch-based": Topic.SKETCH,
        "sketch based": Topic.SKETCH,
    }
    
    # PDF Type normalization mapping
    PDFTYPE_MAPPING = {
        "cursive": PDFType.CURSIVE_HANDWRITING,
        "cursive handwriting": PDFType.CURSIVE_HANDWRITING,
        "cursive-handwriting": PDFType.CURSIVE_HANDWRITING,
        "cursivehandwriting": PDFType.CURSIVE_HANDWRITING,
        "handwriting": PDFType.CURSIVE_HANDWRITING,
        "tracing": PDFType.NORMAL_TRACING,
        "normal tracing": PDFType.NORMAL_TRACING,
        "normal-tracing": PDFType.NORMAL_TRACING,
        "normaltracing": PDFType.NORMAL_TRACING,
        "practice": PDFType.PRACTICE_WRITING,
        "practice writing": PDFType.PRACTICE_WRITING,
        "practice-writing": PDFType.PRACTICE_WRITING,
        "practicewriting": PDFType.PRACTICE_WRITING,
        "worksheet": PDFType.WORKSHEET,
        "reading": PDFType.READING_COMPREHENSION,
        "reading comprehension": PDFType.READING_COMPREHENSION,
        "reading-comprehension": PDFType.READING_COMPREHENSION,
    }
    
    # Content length mapping
    CONTENT_LENGTH_MAPPING = {
        "short": ContentLength.SHORT,
        "5 lines": ContentLength.SHORT,
        "10 lines": ContentLength.SHORT,
        "medium": ContentLength.MEDIUM,
        "10-25 lines": ContentLength.MEDIUM,
        "15 lines": ContentLength.MEDIUM,
        "25 lines": ContentLength.MEDIUM,
        "long": ContentLength.LONG,
        "25+ lines": ContentLength.LONG,
        "30 lines": ContentLength.LONG,
    }
    
    # Font size mapping
    FONTSIZE_MAPPING = {
        "small": FontSize.SMALL,
        "s": FontSize.SMALL,
        "medium": FontSize.MEDIUM,
        "m": FontSize.MEDIUM,
        "large": FontSize.LARGE,
        "l": FontSize.LARGE,
        "xl": FontSize.LARGE,
    }
    
    # Theme mapping
    THEME_MAPPING = {
        "space": Theme.SPACE,
        "animals": Theme.ANIMALS,
        "animal": Theme.ANIMALS,
        "nature": Theme.NATURE,
        "ocean": Theme.OCEAN,
        "princess": Theme.PRINCESS,
        "dinosaur": Theme.DINOSAUR,
        "dinosaurs": Theme.DINOSAUR,
        "robotics": Theme.ROBOTICS,
        "robot": Theme.ROBOTICS,
        "science": Theme.SCIENCE_LAB,
        "science lab": Theme.SCIENCE_LAB,
        "science-lab": Theme.SCIENCE_LAB,
        "neutral": Theme.NEUTRAL,
    }
    
    def __init__(self):
        super().__init__("csv-intake-agent")
    
    async def execute(self, state: PipelineState) -> AgentResult:
        """Validate and normalize CSV record"""
        try:
            self._log_execution("processing_csv_record")
            
            if not state.job_definition:
                return AgentResult(
                    success=False,
                    message="No CSV record to process",
                    error="job_definition not provided in state"
                )
            
            # Job definition already normalized by caller
            return AgentResult(
                success=True,
                message="CSV validation completed",
                data=state.job_definition
            )
        except Exception as e:
            self._log_error("csv_processing_failed", error=str(e))
            return AgentResult(
                success=False,
                message="CSV validation failed",
                error=str(e)
            )
    
    def validate_record(self, record: CSVRecord) -> tuple[bool, Optional[str]]:
        """Validate CSV record schema"""
        required_fields = [
            "grade", "topic", "pdf_type", "content_length",
            "font_size", "difficulty_level", "language"
        ]
        
        for field in required_fields:
            value = getattr(record, field, None)
            if not value or (isinstance(value, str) and not value.strip()):
                return False, f"Missing required field: {field}"
        
        return True, None
    
    def normalize_grade(self, grade_str: str) -> Optional[Grade]:
        """Normalize grade string to Grade enum"""
        normalized = grade_str.lower().strip()
        return self.GRADE_MAPPING.get(normalized)
    
    def normalize_topic(self, topic_str: str) -> Optional[Topic]:
        """Normalize topic string to Topic enum"""
        normalized = topic_str.lower().strip()
        return self.TOPIC_MAPPING.get(normalized)
    
    def normalize_pdf_type(self, pdf_type_str: str) -> Optional[PDFType]:
        """Normalize PDF type string to PDFType enum"""
        normalized = pdf_type_str.lower().strip()
        return self.PDFTYPE_MAPPING.get(normalized)
    
    def normalize_content_length(self, length_str: str) -> Optional[ContentLength]:
        """Normalize content length string to ContentLength enum"""
        normalized = length_str.lower().strip()
        return self.CONTENT_LENGTH_MAPPING.get(normalized)
    
    def normalize_font_size(self, size_str: str) -> Optional[FontSize]:
        """Normalize font size string to FontSize enum"""
        normalized = size_str.lower().strip()
        return self.FONTSIZE_MAPPING.get(normalized)
    
    def normalize_difficulty(self, difficulty_str: str) -> Optional[DifficultyLevel]:
        """Normalize difficulty string to DifficultyLevel enum"""
        normalized = difficulty_str.lower().strip()
        try:
            return DifficultyLevel(normalized)
        except ValueError:
            return None
    
    def normalize_language(self, language_str: str) -> Optional[Language]:
        """Normalize language string to Language enum"""
        normalized = language_str.lower().strip()
        try:
            return Language(normalized)
        except ValueError:
            return None
    
    def normalize_theme(self, theme_str: str) -> Optional[Theme]:
        """Normalize theme string to Theme enum"""
        if not theme_str:
            return Theme.NEUTRAL
        normalized = theme_str.lower().strip()
        return self.THEME_MAPPING.get(normalized, Theme.NEUTRAL)
    
    def normalize_csv_to_job(self, record: CSVRecord) -> tuple[Optional[JobDefinition], list[str]]:
        """Convert and normalize CSV record to JobDefinition"""
        errors = []
        
        # Validate required fields
        is_valid, error_msg = self.validate_record(record)
        if not is_valid:
            errors.append(error_msg)
            return None, errors
        
        # Normalize each field
        grade = self.normalize_grade(record.grade)
        if not grade:
            errors.append(f"Invalid grade: {record.grade}")
        
        topic = self.normalize_topic(record.topic)
        if not topic:
            errors.append(f"Invalid topic: {record.topic}")
        
        pdf_type = self.normalize_pdf_type(record.pdf_type)
        if not pdf_type:
            errors.append(f"Invalid pdf_type: {record.pdf_type}")
        
        content_length = self.normalize_content_length(record.content_length)
        if not content_length:
            errors.append(f"Invalid content_length: {record.content_length}")
        
        font_size = self.normalize_font_size(record.font_size)
        if not font_size:
            errors.append(f"Invalid font_size: {record.font_size}")
        
        difficulty = self.normalize_difficulty(record.difficulty_level)
        if not difficulty:
            errors.append(f"Invalid difficulty_level: {record.difficulty_level}")
        
        language = self.normalize_language(record.language)
        if not language:
            errors.append(f"Invalid language: {record.language}")
        
        # If any critical errors, return early
        if errors:
            return None, errors
        
        # Process optional fields with defaults
        theme = self.normalize_theme(record.theme or "neutral")
        
        keywords = []
        if record.keywords:
            keywords = [
                keyword.strip()
                for keyword in re.split(r"[,;]", record.keywords)
                if keyword.strip()
            ]
        
        output_count = max(1, record.output_count)
        
        # Create JobDefinition
        job = JobDefinition(
            grade=grade,
            topic=topic,
            pdf_type=pdf_type,
            content_length=content_length,
            font_size=font_size,
            difficulty_level=difficulty,
            language=language,
            theme=theme,
            keywords=keywords,
            output_count=output_count,
        )
        
        return job, errors
    
    def infer_defaults(self, record: CSVRecord) -> CSVRecord:
        """Infer missing values with sensible defaults"""
        if not record.theme:
            record.theme = "neutral"
        if not record.keywords:
            record.keywords = ""
        if record.output_count < 1:
            record.output_count = 1
        
        return record
