"""Curriculum Intelligence Agent - Grade-specific educational standards"""

from src.agents.base_agent import BaseAgent, AgentResult
from src.models import Grade, CurriculumContext, PipelineState


class CurriculumAgent(BaseAgent):
    """Determines grade-specific curriculum guidelines"""
    
    # Grade-level curriculum specifications
    CURRICULUM_SPECS = {
        Grade.PRE_K: {
            "min_sentence_length": 2,
            "max_sentence_length": 5,
            "vocabulary_level": "basic",
            "paragraph_complexity": "simple",
            "comprehension_level": "literal",
            "concepts_allowed": ["colors", "shapes", "animals", "family", "numbers"],
            "concepts_forbidden": ["death", "violence", "complex_math", "abstract"],
            "average_word_length": 3,
        },
        Grade.KG: {
            "min_sentence_length": 2,
            "max_sentence_length": 7,
            "vocabulary_level": "basic",
            "paragraph_complexity": "simple",
            "comprehension_level": "literal",
            "concepts_allowed": ["alphabet", "counting", "simple_words", "emotions"],
            "concepts_forbidden": ["complex_sentences", "abstract_concepts"],
            "average_word_length": 4,
        },
        Grade.GRADE_1: {
            "min_sentence_length": 3,
            "max_sentence_length": 8,
            "vocabulary_level": "basic",
            "paragraph_complexity": "simple",
            "comprehension_level": "literal",
            "concepts_allowed": ["phonics", "sight_words", "simple_stories"],
            "concepts_forbidden": ["past_tense_complex", "complex_punctuation"],
            "average_word_length": 4.5,
        },
        Grade.GRADE_2: {
            "min_sentence_length": 4,
            "max_sentence_length": 10,
            "vocabulary_level": "basic-plus",
            "paragraph_complexity": "simple",
            "comprehension_level": "literal",
            "concepts_allowed": ["sequence", "describing_words", "main_idea", "simple_details"],
            "concepts_forbidden": ["abstract_analysis", "dense_paragraphs"],
            "average_word_length": 5,
        },
        Grade.GRADE_3: {
            "min_sentence_length": 5,
            "max_sentence_length": 12,
            "vocabulary_level": "intermediate",
            "paragraph_complexity": "moderate",
            "comprehension_level": "inferential",
            "concepts_allowed": ["multi_paragraph", "past_tense", "adjectives"],
            "concepts_forbidden": ["complex_abstract", "college_level"],
            "average_word_length": 5.5,
        },
        Grade.GRADE_4: {
            "min_sentence_length": 6,
            "max_sentence_length": 14,
            "vocabulary_level": "intermediate",
            "paragraph_complexity": "moderate",
            "comprehension_level": "inferential",
            "concepts_allowed": ["topic_sentences", "supporting_evidence", "cause_effect", "comparison"],
            "concepts_forbidden": ["college_vocabulary", "overly_symbolic_themes"],
            "average_word_length": 6,
        },
        Grade.GRADE_5: {
            "min_sentence_length": 8,
            "max_sentence_length": 15,
            "vocabulary_level": "intermediate",
            "paragraph_complexity": "moderate",
            "comprehension_level": "inferential",
            "concepts_allowed": ["descriptive_writing", "main_ideas", "supporting_details"],
            "concepts_forbidden": ["college_vocabulary", "complex_abstract"],
            "average_word_length": 6.5,
        },
        Grade.GRADE_6: {
            "min_sentence_length": 9,
            "max_sentence_length": 17,
            "vocabulary_level": "upper-intermediate",
            "paragraph_complexity": "moderate",
            "comprehension_level": "inferential",
            "concepts_allowed": ["evidence", "comparison", "domain_vocabulary", "clear_transitions"],
            "concepts_forbidden": ["college_level", "unsupported_claims"],
            "average_word_length": 6.8,
        },
        Grade.GRADE_7: {
            "min_sentence_length": 10,
            "max_sentence_length": 19,
            "vocabulary_level": "upper-intermediate",
            "paragraph_complexity": "complex",
            "comprehension_level": "analytical",
            "concepts_allowed": ["analysis", "inference", "claim_evidence_reasoning", "precise_vocabulary"],
            "concepts_forbidden": ["college_level", "vague_generalizations"],
            "average_word_length": 7.2,
        },
        Grade.GRADE_8: {
            "min_sentence_length": 10,
            "max_sentence_length": 20,
            "vocabulary_level": "advanced",
            "paragraph_complexity": "complex",
            "comprehension_level": "analytical",
            "concepts_allowed": ["critical_thinking", "inference", "analysis", "persuasive"],
            "concepts_forbidden": ["college_level", "overly_abstract"],
            "average_word_length": 7.5,
        },
        Grade.GRADE_9: {
            "min_sentence_length": 12,
            "max_sentence_length": 22,
            "vocabulary_level": "advanced",
            "paragraph_complexity": "complex",
            "comprehension_level": "analytical",
            "concepts_allowed": ["argument", "synthesis", "textual_evidence", "disciplinary_terms"],
            "concepts_forbidden": ["graduate_level", "unexplained_jargon"],
            "average_word_length": 7.8,
        },
        Grade.GRADE_10: {
            "min_sentence_length": 12,
            "max_sentence_length": 24,
            "vocabulary_level": "advanced",
            "paragraph_complexity": "complex",
            "comprehension_level": "analytical",
            "concepts_allowed": ["nuanced_analysis", "evaluation", "structured_argument", "technical_precision"],
            "concepts_forbidden": ["graduate_level", "unsupported_complexity"],
            "average_word_length": 8,
        },
    }
    
    def __init__(self):
        super().__init__("curriculum-agent")
    
    async def execute(self, state: PipelineState) -> AgentResult:
        """Get curriculum context for grade"""
        try:
            if not state.job_definition:
                return AgentResult(
                    success=False,
                    message="No job definition provided",
                    error="Missing job_definition in state"
                )
            
            self._log_execution(
                "fetching_curriculum",
                grade=state.job_definition.grade.value
            )
            
            curriculum = self.get_curriculum_context(state.job_definition.grade)
            
            return AgentResult(
                success=True,
                message=f"Curriculum context loaded for {state.job_definition.grade.value}",
                data=curriculum
            )
        except Exception as e:
            self._log_error("curriculum_fetch_failed", error=str(e))
            return AgentResult(
                success=False,
                message="Curriculum fetch failed",
                error=str(e)
            )
    
    def get_curriculum_context(self, grade: Grade) -> CurriculumContext:
        """Get curriculum specifications for a grade"""
        spec = self.CURRICULUM_SPECS.get(
            grade,
            self.CURRICULUM_SPECS[Grade.GRADE_3]  # default
        )
        
        return CurriculumContext(
            grade=grade,
            min_sentence_length=spec["min_sentence_length"],
            max_sentence_length=spec["max_sentence_length"],
            vocabulary_level=spec["vocabulary_level"],
            paragraph_complexity=spec["paragraph_complexity"],
            comprehension_level=spec["comprehension_level"],
            concepts_allowed=spec["concepts_allowed"],
            concepts_forbidden=spec["concepts_forbidden"],
            average_word_length=spec["average_word_length"],
        )
