"""Data models for PrintReady Factory"""

from dataclasses import dataclass, field
from typing import Any, Optional
from enum import Enum
from datetime import datetime
from uuid import uuid4


class Grade(str, Enum):
    """Grade levels"""
    PRE_K = "pre-k"
    KG = "kg"
    GRADE_1 = "grade-1"
    GRADE_2 = "grade-2"
    GRADE_3 = "grade-3"
    GRADE_4 = "grade-4"
    GRADE_5 = "grade-5"
    GRADE_6 = "grade-6"
    GRADE_7 = "grade-7"
    GRADE_8 = "grade-8"
    GRADE_9 = "grade-9"
    GRADE_10 = "grade-10"


class Topic(str, Enum):
    """Content topics"""
    ESSAY = "essay"
    BOOK_SUMMARY = "book-summary"
    PASSAGE_WRITING = "passage-writing"
    SHORT_STORY = "short-story"
    SUBJECT_TOPIC = "subject-topic"
    POEM = "poem"
    LETTER_WRITING = "letter-writing"
    READING_COMPREHENSION = "reading-comprehension"
    BIOGRAPHY ="biography"
    SKETCH = "sketch"


class PDFType(str, Enum):
    """PDF document types"""
    CURSIVE_HANDWRITING = "cursive-handwriting"
    NORMAL_TRACING = "normal-tracing"
    PRACTICE_WRITING = "practice-writing"
    WORKSHEET = "worksheet"
    READING_COMPREHENSION = "reading-comprehension"


class ContentLength(str, Enum):
    """Content length specifications"""
    SHORT = "short"      # 5-10 lines
    MEDIUM = "medium"    # 10-25 lines
    LONG = "long"        # 25+ lines


class FontSize(str, Enum):
    """Font size options"""
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


class DifficultyLevel(str, Enum):
    """Difficulty levels"""
    EASY = "easy"
    MEDIUM = "medium"
    ADVANCED = "advanced"


class Language(str, Enum):
    """Supported languages"""
    ENGLISH = "english"
    HINDI = "hindi"
    MARATHI = "marathi"
    SPANISH = "spanish"
    FRENCH = "french"


class Theme(str, Enum):
    """Visual themes"""
    SPACE = "space"
    ANIMALS = "animals"
    NATURE = "nature"
    OCEAN = "ocean"
    PRINCESS = "princess"
    DINOSAUR = "dinosaur"
    ROBOTICS = "robotics"
    SCIENCE_LAB = "science-lab"
    NEUTRAL = "neutral"


@dataclass
class CSVRecord:
    """Raw CSV record"""
    grade: str
    topic: str
    pdf_type: str
    content_length: str
    font_size: str
    difficulty_level: str
    language: str
    theme: Optional[str] = None
    keywords: Optional[str] = None
    output_count: int = 1


@dataclass
class JobDefinition:
    """Normalized job definition"""
    grade: Grade
    topic: Topic
    pdf_type: PDFType
    content_length: ContentLength
    font_size: FontSize
    difficulty_level: DifficultyLevel
    language: Language
    job_id: str = field(default_factory=lambda: str(uuid4()))
    theme: Theme = Theme.NEUTRAL
    keywords: list[str] = field(default_factory=list)
    output_count: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class CurriculumContext:
    """Grade-specific curriculum guidelines"""
    grade: Grade
    min_sentence_length: int
    max_sentence_length: int
    vocabulary_level: str  # "basic", "intermediate", "advanced"
    paragraph_complexity: str  # "simple", "moderate", "complex"
    comprehension_level: str  # "literal", "inferential", "analytical"
    concepts_allowed: list[str]
    concepts_forbidden: list[str]
    average_word_length: int


@dataclass
class GeneratedContent:
    """Generated content item"""
    job_id: str
    variant_number: int
    content_type: Topic
    content_text: str
    content_id: str = field(default_factory=lambda: str(uuid4()))
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class VariantSet:
    """Set of unique content variants"""
    job_id: str
    variant_id: str = field(default_factory=lambda: str(uuid4()))
    content_items: list[GeneratedContent] = field(default_factory=list)
    uniqueness_scores: dict[str, float] = field(default_factory=dict)
    quality_checks: dict[str, Any] = field(default_factory=dict)


@dataclass
class LayoutSpec:
    """Page layout specification"""
    page_count: int
    lines_per_page: int
    line_height: float  # in inches
    margin_top: float
    margin_bottom: float
    margin_left: float
    margin_right: float
    content_width: float
    content_height: float
    page_size: str = "A4"
    orientation: str = "portrait"
    include_answer_key: bool = False
    handwriting_line_count: int = 0


@dataclass
class DesignAssets:
    """Design and visual assets"""
    theme: Theme
    border_style: str
    header_style: str
    footer_style: str
    icon_set: str
    color_scheme: dict[str, str]
    accent_color: str = "#2563eb"
    background_color: str = "#ffffff"


@dataclass
class HandwritingSpec:
    """Handwriting worksheet guidance"""
    enabled: bool
    line_style: str
    line_spacing: float
    show_baseline: bool
    show_midline: bool
    trace_text: bool
    practice_lines: int


@dataclass
class PDFDocument:
    """Generated PDF document"""
    job_id: str
    file_path: str
    file_size: int
    page_count: int
    pdf_id: str = field(default_factory=lambda: str(uuid4()))
    metadata: dict[str, Any] = field(default_factory=dict)
    quality_score: float = 0.0
    validation_results: dict[str, Any] = field(default_factory=dict)


@dataclass
class Metadata:
    """Product metadata for marketplace"""
    title: str
    description: str
    keywords: list[str]
    tags: list[str]
    category: str
    grade: Grade
    topic: Topic
    theme: Theme
    language: Language
    page_count: int
    difficulty_level: DifficultyLevel
    readability_score: float
    estimated_age_range: str


@dataclass
class CatalogEntry:
    """Catalog index entry"""
    pdf_id: str
    metadata: Metadata
    storage_path: str
    entry_id: str = field(default_factory=lambda: str(uuid4()))
    vector_embedding: Optional[list[float]] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PipelineState:
    """State tracking for agentic pipeline"""
    job_id: str
    current_stage: str  # "intake", "curriculum", "content", "variant", "layout", "design", "pdf", "qa", "metadata", "storage", "catalog"
    job_definition: Optional[JobDefinition] = None
    curriculum_context: Optional[CurriculumContext] = None
    generated_content: Optional[GeneratedContent] = None
    variants: Optional[VariantSet] = None
    handwriting_spec: Optional[HandwritingSpec] = None
    layout_spec: Optional[LayoutSpec] = None
    design_assets: Optional[DesignAssets] = None
    pdf_document: Optional[PDFDocument] = None
    pdf_documents: list[PDFDocument] = field(default_factory=list)
    metadata: Optional[Metadata] = None
    metadata_items: list[Metadata] = field(default_factory=list)
    storage_paths: list[str] = field(default_factory=list)
    catalog_entry: Optional[CatalogEntry] = None
    catalog_entries: list[CatalogEntry] = field(default_factory=list)
    execution_trace: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
