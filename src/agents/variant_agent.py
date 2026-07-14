"""Variant Generation Agent - Creates unique content variants with similarity scoring"""

from typing import Optional
import hashlib
import re
from difflib import SequenceMatcher
from src.agents.base_agent import BaseAgent, AgentResult
from src.models import (
    GeneratedContent, VariantSet, Topic, PipelineState
)


class VariantGenerationAgent(BaseAgent):
    """Generates unique content variants with uniqueness scoring"""

    VARIANT_PLANS = [
        {
            "name": "Arun",
            "setting_action": "learning walk",
            "tool": "field-note card",
            "angle": "cause and effect",
            "problem": "the first explanation was too broad",
            "evidence": "one observation matched with one vocabulary word",
        },
        {
            "name": "Tara",
            "setting_action": "partner station",
            "tool": "compare-and-contrast box",
            "angle": "similarities and differences",
            "problem": "two examples looked alike but proved different ideas",
            "evidence": "a labelled detail and a revised sentence",
        },
        {
            "name": "Nikhil",
            "setting_action": "small-group challenge",
            "tool": "claim-evidence-reasoning chart",
            "angle": "evidence and reasoning",
            "problem": "the group had a claim but not enough support",
            "evidence": "two clues connected by a because statement",
        },
        {
            "name": "Sofia",
            "setting_action": "classroom demonstration",
            "tool": "sequence map",
            "angle": "order and change",
            "problem": "the steps were out of order",
            "evidence": "a first-next-final explanation",
        },
        {
            "name": "Rehan",
            "setting_action": "reflection task",
            "tool": "exit ticket",
            "angle": "main idea and detail",
            "problem": "the answer repeated the topic without explaining it",
            "evidence": "a precise detail plus a concluding thought",
        },
    ]
    
    def __init__(self, llm_provider=None):
        super().__init__("variant-generation-agent", llm_provider=llm_provider)
    
    async def execute(self, state: PipelineState) -> AgentResult:
        """Generate content variants"""
        try:
            if not state.job_definition or not state.generated_content:
                return AgentResult(
                    success=False,
                    message="Missing job definition or generated content",
                    error="Required state not available"
                )
            
            output_count = state.job_definition.output_count
            
            self._log_execution(
                "generating_variants",
                count=output_count,
                topic=state.job_definition.topic.value
            )
            
            # Generate variants
            variants = await self._generate_variants(
                state.generated_content,
                output_count,
                state
            )
            
            if not variants or len(variants) < output_count:
                self._log_error(
                    "insufficient_variants",
                    requested=output_count,
                    generated=len(variants)
                )
            
            # Create VariantSet
            variant_set = VariantSet(
                job_id=state.job_id,
                content_items=variants,
            )
            
            # Score uniqueness
            uniqueness_scores = self._calculate_uniqueness_scores(variants)
            variant_set.uniqueness_scores = uniqueness_scores
            
            # Quality checks
            quality_checks = self._run_quality_checks(variants)
            variant_set.quality_checks = quality_checks
            
            # Check if meets minimum threshold
            settings = __import__('src.config', fromlist=['get_settings']).get_settings()
            min_uniqueness = settings.content.min_uniqueness_score
            
            avg_uniqueness = sum(uniqueness_scores.values()) / len(uniqueness_scores) if uniqueness_scores else 0
            
            if avg_uniqueness < min_uniqueness:
                return AgentResult(
                    success=False,
                    message=f"Uniqueness score {avg_uniqueness:.2f} below threshold {min_uniqueness}",
                    error="Quality threshold not met",
                    data=variant_set
                )
            
            return AgentResult(
                success=True,
                message=f"Generated {len(variants)} unique variants",
                data=variant_set
            )
        
        except Exception as e:
            self._log_error("variant_generation_failed", error=str(e))
            return AgentResult(
                success=False,
                message="Variant generation failed",
                error=str(e)
            )
    
    async def _generate_variants(
        self,
        base_content: GeneratedContent,
        count: int,
        state: PipelineState
    ) -> list[GeneratedContent]:
        """Generate unique content variants"""
        variants = [base_content]
        
        for i in range(2, count + 1):
            if self.llm:
                # Generate via LLM
                variant = await self._generate_variant_via_llm(
                    base_content,
                    i,
                    state
                )
            else:
                # Generate via transformation
                variant = self._generate_variant_via_transformation(
                    base_content,
                    i,
                    state
                )
            
            if variant:
                variants.append(variant)
        
        return variants
    
    async def _generate_variant_via_llm(
        self,
        base_content: GeneratedContent,
        variant_number: int,
        state: PipelineState
    ) -> Optional[GeneratedContent]:
        """Generate variant using LLM"""
        try:
            job = state.job_definition
            
            prompt = f"""Create a unique variant #{variant_number} of this content:

Original Content:
{base_content.content_text[:1000]}

Requirements:
- Maintain the same topic: {job.topic.value}
- Keep the same grade level: {job.grade.value}
- Use different wording and examples
- Ensure it's significantly different (use different vocabulary, structure, examples)
- Do NOT copy phrases from the original
- Maintain the same content length (approximately {job.content_length.value} length)

Return only the new content, no explanations."""
            
            self._log_execution("generating_variant_via_llm", variant=variant_number)
            new_text = await self._call_llm(prompt)
            
            if not new_text or len(new_text) < 50:
                return None
            
            return GeneratedContent(
                job_id=base_content.job_id,
                variant_number=variant_number,
                content_type=base_content.content_type,
                content_text=new_text.strip(),
                metadata={
                    "variant_number": variant_number,
                    "generated_via": "llm",
                }
            )
        
        except Exception as e:
            self._log_error("llm_variant_generation_failed", variant=variant_number, error=str(e))
            return None
    
    def _generate_variant_via_transformation(
        self,
        base_content: GeneratedContent,
        variant_number: int,
        state: PipelineState
    ) -> Optional[GeneratedContent]:
        """Generate variant through transformation"""
        try:
            distinct_variant = self._generate_distinct_fallback_variant(base_content, variant_number, state)
            if distinct_variant:
                return distinct_variant

            text = base_content.content_text
            
            # Apply multiple transformation strategies
            transformations = [
                self._paraphrase_sentences,
                self._reorder_paragraphs,
                self._expand_contractions,
                self._synonym_replacement,
            ]
            
            # Use different transformation based on variant number
            transform_fn = transformations[(variant_number - 2) % len(transformations)]
            new_text = transform_fn(text)
            
            if not new_text or len(new_text) < 50:
                return None
            
            return GeneratedContent(
                job_id=base_content.job_id,
                variant_number=variant_number,
                content_type=base_content.content_type,
                content_text=new_text,
                metadata={
                    "variant_number": variant_number,
                    "generated_via": "transformation",
                    "transformation_type": transform_fn.__name__,
                }
            )
        
        except Exception as e:
            self._log_error("transformation_failed", variant=variant_number, error=str(e))
            return None

    def _generate_distinct_fallback_variant(
        self,
        base_content: GeneratedContent,
        variant_number: int,
        state: PipelineState
    ) -> Optional[GeneratedContent]:
        """Create a same-brief variant with different examples when no LLM is configured."""
        job = state.job_definition
        if not job:
            return None

        theme = job.theme.value.replace("-", " ")
        topic = job.topic.value.replace("-", " ")
        grade = job.grade.value.replace("-", " ")
        difficulty = job.difficulty_level.value
        focus = self._variant_focus(job)
        plan = self._variant_plan(job, variant_number)

        if base_content.content_type == Topic.SHORT_STORY:
            text = (
                f"{plan['name']} joined a {theme} {plan['setting_action']} with the class. "
                f"The goal was to understand {focus} by studying {plan['angle']}.\n\n"
                f"{plan['name']} used a {plan['tool']} and wrote down {plan['evidence']}. "
                f"A partner asked why the detail mattered, so {plan['name']} connected it to the lesson instead of guessing.\n\n"
                f"Later, a problem appeared: {plan['problem']}. "
                f"They talked respectfully, fixed their explanation, and chose stronger words for a {difficulty} {grade} answer.\n\n"
                f"When {plan['name']} presented, the class saw how the {theme} setting helped explain {focus}. "
                "The class learned that careful examples make writing clearer than repeated wording."
            )
        elif base_content.content_type == Topic.POEM:
            text = (
                f"I look inside the {theme} scene,\n"
                f"For {plan['angle']} clear and clean.\n"
                f"I name one fact, then ask why,\n"
                f"With {plan['tool']} nearby.\n\n"
                f"{focus.title()} starts to grow,\n"
                f"When {plan['evidence']} helps me know.\n"
                f"I read, explain, and then review,\n"
                f"To make my thinking clear and true."
            )
        elif base_content.content_type in {Topic.PASSAGE_WRITING, Topic.READING_COMPREHENSION}:
            text = (
                f"Passage:\n"
                f"A {theme} example can help students understand {focus} through {plan['angle']}. "
                f"Readers should first find the main idea. Then they should underline details that prove or explain it.\n\n"
                f"For a {difficulty} {grade} task, one detail is not enough, especially when {plan['problem']}. "
                f"Students should compare two clues, decide which one is stronger, and explain their answer in a complete sentence.\n\n"
                f"This method keeps the passage meaningful. A {plan['tool']} helps students use vocabulary correctly and connect the {topic} task to real learning.\n\n"
                "Questions:\n"
                "1. What should readers find first?\n"
                "2. Why should students compare two clues?\n"
                f"3. How does the {theme} example support the lesson?"
            )
        elif base_content.content_type == Topic.SKETCH:
            text = (
                f"Sketch prompt: Create a {theme} sketch about {focus} using {plan['angle']}.\n\n"
                "Steps:\n"
                f"1. Draw the main object first and leave room for labels.\n"
                f"2. Add a detail that shows {plan['evidence']}.\n"
                f"3. Use a {plan['tool']} area for one short explanation.\n\n"
                f"Labels: main idea, evidence, {plan['angle']}.\n\n"
                f"Learning caption: This sketch should solve this problem: {plan['problem']}."
            )
        else:
            text = (
                f"This {topic} activity helps {grade} students learn about {focus} through a {theme} example focused on {plan['angle']}. "
                f"The goal is to explain the idea clearly at a {difficulty} level, not to copy a list of words.\n\n"
                f"Students begin by naming the main idea in a {plan['tool']}. Next, they choose one useful detail from the theme and explain how it supports the idea. "
                "Finally, they write a short conclusion that shows what they learned.\n\n"
                f"A strong answer connects {focus} to evidence, especially when {plan['problem']}. "
                "It uses simple, accurate vocabulary and gives the reader a reason to care about the topic."
            )

        return GeneratedContent(
            job_id=base_content.job_id,
            variant_number=variant_number,
            content_type=base_content.content_type,
            content_text=text,
            metadata={
                "variant_number": variant_number,
                "generated_via": "deterministic_variant",
            }
        )

    def _variant_focus(self, job) -> str:
        theme = job.theme.value.replace("-", " ")
        topic = job.topic.value.replace("-", " ")
        return f"{topic} in a {theme} setting"

    def _variant_plan(self, job, variant_number: int) -> dict[str, str]:
        key = f"{job.job_id}:{job.grade.value}:{job.topic.value}:{job.theme.value}:{variant_number}"
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        index = int(digest[:8], 16) % len(self.VARIANT_PLANS)
        return self.VARIANT_PLANS[index]
    
    def _paraphrase_sentences(self, text: str) -> str:
        """Paraphrase sentences for variation"""
        # Simple sentence reordering and minor rewording
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        if len(sentences) > 2:
            # Reorder middle sentences
            middle = sentences[1:-1]
            if len(middle) > 1:
                middle = middle[1:] + [middle[0]]
            sentences = [sentences[0]] + middle + [sentences[-1]]
        
        return ' '.join(sentences)
    
    def _reorder_paragraphs(self, text: str) -> str:
        """Reorder paragraphs for variation"""
        paragraphs = text.split('\n\n')
        
        if len(paragraphs) > 2:
            # Rotate middle paragraphs
            if len(paragraphs) > 3:
                paragraphs = paragraphs[:1] + paragraphs[2:] + paragraphs[1:2]
        
        return '\n\n'.join(paragraphs)
    
    def _expand_contractions(self, text: str) -> str:
        """Expand contractions for variation"""
        contractions_map = {
            "don't": "do not",
            "doesn't": "does not",
            "didn't": "did not",
            "won't": "will not",
            "can't": "cannot",
            "couldn't": "could not",
            "shouldn't": "should not",
            "isn't": "is not",
            "aren't": "are not",
            "wasn't": "was not",
            "weren't": "were not",
            "haven't": "have not",
            "hasn't": "has not",
            "hadn't": "had not",
            "I'm": "I am",
            "you're": "you are",
            "he's": "he is",
            "she's": "she is",
            "it's": "it is",
            "we're": "we are",
            "they're": "they are",
        }
        
        result = text
        for contraction, expanded in contractions_map.items():
            result = re.sub(
                r'\b' + re.escape(contraction) + r'\b',
                expanded,
                result,
                flags=re.IGNORECASE
            )
        
        return result
    
    def _synonym_replacement(self, text: str) -> str:
        """Replace words with synonyms for variation"""
        synonym_map = {
            "important": "significant",
            "good": "excellent",
            "bad": "poor",
            "big": "large",
            "small": "tiny",
            "help": "assist",
            "learn": "discover",
            "study": "examine",
            "think": "consider",
            "say": "mention",
            "show": "demonstrate",
            "use": "utilize",
            "try": "attempt",
            "start": "begin",
            "end": "conclude",
            "make": "create",
            "get": "obtain",
            "put": "place",
            "keep": "maintain",
            "change": "modify",
            "move": "relocate",
        }
        
        result = text
        for word, synonym in synonym_map.items():
            # Replace whole words only
            result = re.sub(
                r'\b' + word + r'\b',
                synonym,
                result,
                flags=re.IGNORECASE
            )
        
        return result
    
    def _calculate_uniqueness_scores(self, variants: list[GeneratedContent]) -> dict[str, float]:
        """Calculate uniqueness scores between variants"""
        scores = {}
        
        for i, variant in enumerate(variants):
            variant_id = f"v{variant.variant_number}"
            
            if i == 0:
                # Base variant has score of 1.0
                scores[variant_id] = 1.0
                continue
            
            # Calculate similarity to previous variants
            similarities = []
            for j in range(i):
                prev_variant = variants[j]
                similarity = self._calculate_similarity(
                    variant.content_text,
                    prev_variant.content_text
                )
                similarities.append(similarity)
            
            # Uniqueness = 1 - average similarity
            avg_similarity = sum(similarities) / len(similarities) if similarities else 0
            uniqueness = max(0, 1.0 - avg_similarity)
            
            scores[variant_id] = uniqueness
        
        return scores
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        # Normalize texts
        text1_norm = text1.lower().strip()
        text2_norm = text2.lower().strip()
        
        # Calculate sequence matcher ratio
        matcher = SequenceMatcher(None, text1_norm, text2_norm)
        sequence_ratio = matcher.ratio()
        
        # Calculate word-level similarity
        words1 = set(text1_norm.split())
        words2 = set(text2_norm.split())
        common_words = words1 & words2
        
        if words1 or words2:
            word_ratio = len(common_words) / (len(words1 | words2))
        else:
            word_ratio = 0
        
        # Combined similarity (weighted average)
        similarity = (sequence_ratio * 0.4) + (word_ratio * 0.6)
        
        return similarity
    
    def _run_quality_checks(self, variants: list[GeneratedContent]) -> dict:
        """Run quality checks on variants"""
        checks = {
            "total_variants": len(variants),
            "all_non_empty": all(len(v.content_text) > 50 for v in variants),
            "length_consistency": self._check_length_consistency(variants),
            "duplicate_detection": self._check_for_duplicates(variants),
            "avg_length": sum(len(v.content_text) for v in variants) / len(variants) if variants else 0,
        }
        
        return checks
    
    def _check_length_consistency(self, variants: list[GeneratedContent]) -> bool:
        """Check if variant lengths are reasonably consistent"""
        if len(variants) < 2:
            return True
        
        lengths = [len(v.content_text) for v in variants]
        avg_length = sum(lengths) / len(lengths)
        
        # Check if all variants are within 20-150% of average
        return all(
            (avg_length * 0.2) < length < (avg_length * 1.5)
            for length in lengths
        )
    
    def _check_for_duplicates(self, variants: list[GeneratedContent]) -> bool:
        """Check for duplicate or near-duplicate variants"""
        for i in range(len(variants)):
            for j in range(i + 1, len(variants)):
                similarity = self._calculate_similarity(
                    variants[i].content_text,
                    variants[j].content_text
                )
                if similarity > 0.9:  # > 90% similar = potential duplicate
                    return False
        
        return True
