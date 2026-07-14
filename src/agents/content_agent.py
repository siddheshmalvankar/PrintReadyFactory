"""Content Generation Agent - Creates age-appropriate educational content"""

import hashlib
from typing import Optional
from src.agents.base_agent import BaseAgent, AgentResult
from src.models import (
    Topic, GeneratedContent, PipelineState, CurriculumContext
)


class ContentGenerationAgent(BaseAgent):
    """Generates educational content based on grade and curriculum context"""

    THEME_CONTEXT = {
        "animals": {
            "setting": "a familiar place where children notice pets, birds, and wild animals",
            "details": ["animal needs", "kind care", "safe habitats", "daily behavior"],
            "example": "watching how an animal eats, rests, moves, and responds to people",
        },
        "dinosaur": {
            "setting": "a fossil dig where students compare bones, tracks, and museum clues",
            "details": ["fossils", "extinction", "ancient habitats", "scientific evidence"],
            "example": "using a fossil mark to infer how an ancient animal may have lived",
        },
        "nature": {
            "setting": "a school garden, park, or forest trail",
            "details": ["plants", "soil", "clean air", "water", "seasonal change"],
            "example": "observing how trees give shade, hold soil, and support living things",
        },
        "ocean": {
            "setting": "a coast, tide pool, or underwater ecosystem",
            "details": ["waves", "reefs", "marine life", "currents", "conservation"],
            "example": "noticing how a reef gives shelter to many sea animals",
        },
        "princess": {
            "setting": "a fair castle where choices, courage, and kindness matter",
            "details": ["responsibility", "brave decisions", "helping others", "fair rules"],
            "example": "solving a problem for the whole kingdom with patience and fairness",
        },
        "robotics": {
            "setting": "a classroom robotics lab where students design, test, and improve machines",
            "details": ["sensors", "instructions", "testing", "teamwork", "problem solving"],
            "example": "changing one instruction so a robot can complete a task more accurately",
        },
        "science lab": {
            "setting": "a safe classroom lab where students observe, test, and record results",
            "details": ["questions", "materials", "observations", "fair tests", "evidence"],
            "example": "changing one variable and recording what happens",
        },
        "space": {
            "setting": "a night-sky lesson about stars, planets, and careful observation",
            "details": ["planets", "orbits", "stars", "gravity", "exploration"],
            "example": "comparing how planets move around the Sun",
        },
        "neutral": {
            "setting": "a classroom activity connected to everyday life",
            "details": ["clear examples", "useful vocabulary", "careful thinking", "practice"],
            "example": "using one real example to explain a new idea",
        },
    }

    VOCABULARY_GUIDANCE = {
        "basic": "Use short familiar words, concrete nouns, and simple action verbs. Introduce only one new term at a time.",
        "basic-plus": "Use familiar words with a few clear academic terms such as observe, compare, detail, and reason.",
        "intermediate": "Use precise school vocabulary, supporting details, cause and effect words, and clear transitions.",
        "upper-intermediate": "Use domain vocabulary, evidence language, comparison words, and varied sentence openings.",
        "advanced": "Use disciplined academic vocabulary, analytical verbs, nuanced transitions, and concise explanations of technical terms.",
    }

    VARIATION_PLANS = [
        {
            "names": ("Mira", "Dev"),
            "scenario": "a small group investigation",
            "lens": "field journal",
            "opening": "A good lesson can begin with one detail that almost gets missed.",
            "closing": "That is the kind of learning students can carry into the next page, not just the next answer.",
            "artifact": "observation chart",
            "question": "Which detail best explains the main idea?",
            "challenge": "their first answer was too general",
            "evidence": "a labelled example and one careful note",
            "reflection": "clear evidence turns a simple answer into a stronger explanation",
        },
        {
            "names": ("Aanya", "Kabir"),
            "scenario": "a classroom station activity",
            "lens": "guided discovery",
            "opening": "The class did not begin with a definition; it began with something worth noticing.",
            "closing": "By the end, the topic feels less like a word to memorize and more like an idea to use.",
            "artifact": "three-part notebook entry",
            "question": "How can one visible clue support a larger lesson?",
            "challenge": "two clues seemed useful, but only one proved the idea",
            "evidence": "a comparison between an observation and a vocabulary word",
            "reflection": "good learners compare details before they choose a conclusion",
        },
        {
            "names": ("Leah", "Sam"),
            "scenario": "a guided worksheet discussion",
            "lens": "problem-solving note",
            "opening": "At first, the answer looked simple, but the evidence made the class slow down.",
            "closing": "The strongest work is not the fastest answer; it is the answer that can be explained.",
            "artifact": "claim-evidence-reasoning box",
            "question": "What changed after the evidence was reviewed?",
            "challenge": "the group needed to revise a sentence that sounded vague",
            "evidence": "a before-and-after explanation",
            "reflection": "revision helps students make their thinking more exact",
        },
        {
            "names": ("Ishan", "Nora"),
            "scenario": "a partner reading and sketch task",
            "lens": "visual thinking",
            "opening": "Sometimes a sketch helps students understand what a paragraph cannot show at once.",
            "closing": "When words and pictures work together, the lesson becomes easier to remember.",
            "artifact": "quick sketch with labels",
            "question": "What should be labelled so another student understands the idea?",
            "challenge": "the drawing had details but no explanation",
            "evidence": "two labels connected to one sentence",
            "reflection": "labels and sentences work together when they explain the same idea",
        },
        {
            "names": ("Riya", "Omar"),
            "scenario": "a review task before sharing with the class",
            "lens": "revision workshop",
            "opening": "The first draft was clear enough to start, but not strong enough to publish.",
            "closing": "Careful revision turns ordinary classroom work into something ready to share.",
            "artifact": "exit-ticket response",
            "question": "Which words make the explanation grade appropriate?",
            "challenge": "the first draft used repeated words",
            "evidence": "a stronger vocabulary choice and a supporting detail",
            "reflection": "precise vocabulary helps readers understand why the example matters",
        },
    ]

    FRESH_DETAILS = [
        "a surprising first observation",
        "a revised sentence with stronger evidence",
        "a labelled detail another student can check",
        "a before-and-after comparison",
        "a careful question written in the margin",
        "a vocabulary choice that changes the explanation",
        "a second example that tests the first idea",
    ]

    BLOOM_TASKS = {
        "literal": "remember key facts, explain the main idea, and answer one careful why question",
        "inferential": "summarize, compare details, infer meaning, and justify an answer with evidence",
        "analytical": "analyze relationships, evaluate evidence, form a reasoned opinion, and create a fresh response",
    }

    BANNED_AI_PHRASES = {
        "In conclusion,": "The lasting idea is that",
        "Overall,": "A reader may remember that",
        "This shows that": "This detail suggests",
        "We should": "One helpful choice is to",
        "I like": "I notice",
        "There was once": "On an ordinary day",
    }
    
    # Prompt templates for different content types
    CONTENT_PROMPTS = {
        Topic.ESSAY: """Write a {grade} level essay using this content brief:
{content_brief}
        
Constraints:
- Vocabulary level: {vocabulary_level}
- Sentence length: {min_sentence} to {max_sentence} words
- Paragraph complexity: {paragraph_complexity}
- Comprehension level: {comprehension_level}
- Difficulty: {difficulty}
- Length: approximately {content_lines} lines

Do NOT include:
{forbidden_concepts}

Use the theme, topic type, difficulty, grade level, and curriculum constraints together.
You MUST include age-appropriate content that teaches the student about the subject.
Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.
Return only the essay body, no explanations.""",

        Topic.SHORT_STORY: """Write a {grade} level short story using this content brief:
{content_brief}

Constraints:
- Vocabulary level: {vocabulary_level}
- Sentence length: {min_sentence} to {max_sentence} words
- Paragraph complexity: {paragraph_complexity}
- Include a moral or lesson at the end
- Difficulty: {difficulty}
- Length: approximately {content_lines} lines

Do NOT include:
{forbidden_concepts}

The story should use the theme as its setting and include a clear beginning, middle, and ending.
Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.
Return only the story body, no explanations.""",

        Topic.PASSAGE_WRITING: """Write a {grade} level reading passage using this content brief:
{content_brief}

Include comprehension questions at the end.

Constraints:
- Vocabulary level: {vocabulary_level}
- Sentence length: {min_sentence} to {max_sentence} words
- Comprehension level: {comprehension_level}
- Difficulty: {difficulty}
- Length: approximately {content_lines} lines

Do NOT include:
{forbidden_concepts}

Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.

Format the output as:
[PASSAGE]
...passage content...
[/PASSAGE]

[QUESTIONS]
Q1. ?
Q2. ?
Q3. ?
[/QUESTIONS]""",

        Topic.BOOK_SUMMARY: """Write a {grade} level book summary using this content brief:
{content_brief}

Constraints:
- Vocabulary level: {vocabulary_level}
- Sentence length: {min_sentence} to {max_sentence} words
- Paragraph complexity: {paragraph_complexity}
- Comprehension level: {comprehension_level}
- Difficulty: {difficulty}
- Length: approximately {content_lines} lines

Do NOT include:
{forbidden_concepts}

Create a fictional but age-appropriate book summary that teaches through the theme and topic type.
Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.
Return only the summary body.""",

        Topic.POEM: """Write a {grade} level poem using this content brief:
{content_brief}

Constraints:
- Vocabulary level: {vocabulary_level}
- Word length: average {avg_word_length} characters
- Rhyming: simple rhyme scheme
- Difficulty: {difficulty}
- Length: approximately {content_lines} lines

Do NOT include:
{forbidden_concepts}

Make the poem fun and engaging for {grade} students.
Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.
Return only the poem.""",

        Topic.LETTER_WRITING: """Write a {grade} level letter using this content brief:
{content_brief}

Constraints:
- Vocabulary level: {vocabulary_level}
- Sentence length: {min_sentence} to {max_sentence} words
- Paragraph complexity: {paragraph_complexity}
- Difficulty: {difficulty}

Do NOT include:
{forbidden_concepts}

Format as a proper letter with greeting, body, and closing.
Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.
Return only the letter content.""",

        Topic.READING_COMPREHENSION: """Create a {grade} level reading comprehension exercise using this content brief:
{content_brief}

Include:
1. A short passage (approximately {content_lines} lines)
2. Comprehension questions
3. Answer key

Constraints:
- Vocabulary level: {vocabulary_level}
- Comprehension level: {comprehension_level}
- Difficulty: {difficulty}

Do NOT include:
{forbidden_concepts}

Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.

Format as:
[PASSAGE]
...content...
[/PASSAGE]

[QUESTIONS]
Q1. ?
Q2. ?
Q3. ?
Q4. ?
Q5. ?
[/QUESTIONS]

[ANSWERS]
A1. Answer
A2. Answer
A3. Answer
A4. Answer
A5. Answer
[/ANSWERS]""",

        Topic.SUBJECT_TOPIC: """Create educational content for {grade} level using this content brief:
{content_brief}

Constraints:
- Vocabulary level: {vocabulary_level}
- Sentence length: {min_sentence} to {max_sentence} words
- Paragraph complexity: {paragraph_complexity}
- Difficulty: {difficulty}
- Length: approximately {content_lines} lines

Do NOT include:
{forbidden_concepts}

Make the content factual, age-appropriate, and educational.
Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.
Return only the content body.""",

        Topic.BIOGRAPHY: """Write a {grade} level educational biography using this content brief:
{content_brief}

Constraints:
- Vocabulary level: {vocabulary_level}
- Sentence length: {min_sentence} to {max_sentence} words
- Paragraph complexity: {paragraph_complexity}
- Comprehension level: {comprehension_level}
- Difficulty: {difficulty}
- Length: approximately {content_lines} lines

Do NOT include:
{forbidden_concepts}

Create a fictional or public-domain age-appropriate biography connected to the theme. Focus on character traits, learning, effort, and useful contributions.
Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.
Return only the biography body.""",

        Topic.SKETCH: """Create a {grade} level sketch-based learning activity using this content brief:
{content_brief}

Constraints:
- Vocabulary level: {vocabulary_level}
- Sentence length: {min_sentence} to {max_sentence} words
- Comprehension level: {comprehension_level}
- Difficulty: {difficulty}
- Length: approximately {content_lines} lines

Do NOT include:
{forbidden_concepts}

The activity must be appropriate for the grade, theme, and topic. It should describe a simple black-and-white sketch students can draw, trace, label, or color in a printable worksheet.
Do not include a title, subtitle, or heading because the PDF renderer adds the only page title.

Format the output as:
Sketch prompt: ...
Steps:
1. ...
2. ...
3. ...
Labels: ...
Learning caption: ...""",
    }
    
    def __init__(self, llm_provider=None, fallback_enabled: bool = True, llm_error: Optional[str] = None):
        super().__init__("content-generation-agent", llm_provider=llm_provider)
        self.fallback_enabled = fallback_enabled
        self.llm_error = llm_error
    
    async def execute(self, state: PipelineState) -> AgentResult:
        """Generate content based on job definition and curriculum"""
        try:
            if not state.job_definition or not state.curriculum_context:
                return AgentResult(
                    success=False,
                    message="Missing job definition or curriculum context",
                    error="Required state not available"
                )
            
            self._log_execution(
                "generating_content",
                topic=state.job_definition.topic.value,
                grade=state.job_definition.grade.value
            )
            
            # Generate content
            content = await self._generate_content(state)
            
            if not content:
                return AgentResult(
                    success=False,
                    message="Content generation returned empty",
                    error="LLM did not generate valid content"
                )
            
            # Create GeneratedContent object
            generated = GeneratedContent(
                job_id=state.job_id,
                variant_number=1,
                content_type=state.job_definition.topic,
                content_text=content,
                metadata={
                    "grade": state.job_definition.grade.value,
                    "curriculum_applied": True,
                    "length": state.job_definition.content_length.value,
                }
            )
            
            return AgentResult(
                success=True,
                message="Content generated successfully",
                data=generated
            )
        
        except Exception as e:
            self._log_error("content_generation_failed", error=str(e))
            return AgentResult(
                success=False,
                message="Content generation failed",
                error=str(e)
            )
    
    async def _generate_content(self, state: PipelineState) -> Optional[str]:
        """Generate content via LLM or fallback"""
        job = state.job_definition
        curriculum = state.curriculum_context

        if self.llm_error:
            raise RuntimeError(f"LLM initialization failed: {self.llm_error}")
        
        # Build prompt
        prompt = self._build_prompt(job, curriculum)
        
        # If LLM available, use it
        if self.llm:
            try:
                self._log_execution("calling_llm_for_content")
                content = await self._call_llm(prompt)
                return content.strip()
            except Exception as e:
                self._log_error("llm_call_failed", error=str(e))
                if not self.fallback_enabled:
                    raise RuntimeError(f"Configured LLM call failed: {str(e)}") from e
                # Fall through to fallback only when explicitly allowed.
        
        # Fallback: generate template-based content
        if not self.fallback_enabled:
            raise RuntimeError("LLM is configured but unavailable; fallback generation is disabled")
        return self._generate_fallback_content(job, curriculum)
    
    def _build_prompt(self, job, curriculum: CurriculumContext) -> str:
        """Build LLM prompt with curriculum context"""
        template = self.CONTENT_PROMPTS.get(
            job.topic,
            self.CONTENT_PROMPTS[Topic.ESSAY]
        )
        
        # Calculate content lines based on content_length
        content_lines_map = {
            "short": "8-10",
            "medium": "15-20",
            "long": "25-30",
        }
        content_lines = content_lines_map.get(job.content_length.value, "15-20")
        
        # Build forbidden concepts string
        forbidden = "\n- ".join(curriculum.concepts_forbidden)
        content_brief = self._build_content_brief(job)
        
        prompt = template.format(
            grade=job.grade.value,
            content_brief=content_brief,
            vocabulary_level=curriculum.vocabulary_level,
            min_sentence=curriculum.min_sentence_length,
            max_sentence=curriculum.max_sentence_length,
            paragraph_complexity=curriculum.paragraph_complexity,
            comprehension_level=curriculum.comprehension_level,
            difficulty=job.difficulty_level.value,
            content_lines=content_lines,
            avg_word_length=curriculum.average_word_length,
            forbidden_concepts=forbidden,
        )
        
        return prompt
    
    def _generate_fallback_content(self, job, curriculum: CurriculumContext) -> str:
        """Generate template-based content without LLM"""
        focus = self._focus_phrase(job)
        theme = job.theme.value.replace("-", " ")
        context = self._theme_context(theme)
        grade_label = job.grade.value.replace("-", " ")
        difficulty = job.difficulty_level.value
        plan = self._variation_plan(job)

        generators = {
            Topic.ESSAY: self._fallback_essay,
            Topic.SHORT_STORY: self._fallback_short_story,
            Topic.PASSAGE_WRITING: self._fallback_passage,
            Topic.READING_COMPREHENSION: self._fallback_reading_comprehension,
            Topic.BOOK_SUMMARY: self._fallback_book_summary,
            Topic.POEM: self._fallback_poem,
            Topic.LETTER_WRITING: self._fallback_letter,
            Topic.SUBJECT_TOPIC: self._fallback_subject_topic,
            Topic.BIOGRAPHY: self._fallback_biography,
            Topic.SKETCH: self._fallback_sketch,
        }
        generator = generators.get(job.topic, self._fallback_subject_topic)
        content = generator(focus, theme, context, grade_label, difficulty, curriculum, plan)
        if job.topic not in {Topic.POEM, Topic.SKETCH}:
            content = self._ensure_elaborative_content(content, focus, theme, context, difficulty, curriculum, plan, job)
        return self._polish_content(content)

    def _fallback_essay(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        terms = self._vocabulary_terms(theme, context, curriculum)
        return (
            f"{plan['opening']} The fresh focus is {plan['fresh_detail']}. In this {plan['lens']}, {focus} helps students connect classroom learning with the world around them. "
            f"For {grade_label} students, a {theme} theme becomes meaningful through {plan['scenario']}.\n\n"
            f"In {context['setting']}, students can observe {detail_a} and {detail_b}. "
            f"These details show that learning is not only about remembering facts. It is also about noticing patterns, asking careful questions, and explaining evidence. "
            f"Useful vocabulary for this idea includes {terms[0]}, {terms[1]}, and {terms[2]}.\n\n"
            f"One guiding question is: {plan['question']} Students can answer it by using {plan['evidence']} from {context['example']} and {plan['fresh_detail']}. "
            f"This example helps students understand cause and effect. "
            f"At a {difficulty} level, they should be able to describe what happened, why it happened, and how it connects to {focus}.\n\n"
            f"{focus.title()} also teaches responsibility. When students understand {detail_c}, they can make better choices and share clearer ideas with others. "
            f"If {plan['challenge']}, the best next step is to revise the answer with a stronger detail.\n\n"
            f"The lasting idea is that the {theme} theme gives students concrete examples for {focus}. "
            f"{plan['closing']} It supports vocabulary, careful thinking, and confident writing because {plan['reflection']}."
        )

    def _fallback_short_story(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        terms = self._vocabulary_terms(theme, context, curriculum)
        name_a, name_b = plan["names"]
        return (
            f"{plan['opening']} {name_a} and {name_b} were working on a {theme} class project about {focus}. "
            f"Their teacher asked them to find one real clue in {context['setting']} and explain what it meant.\n\n"
            f"At first, the clue seemed small. {name_a} noticed {detail_a}, while {name_b} wrote notes in a {plan['artifact']} about {detail_b}. "
            f"They compared their ideas and realized that good learning begins with patient observation. "
            f"Their teacher asked them to use words like {terms[0]} and {terms[1]} so their explanation would be exact.\n\n"
            f"Then a problem appeared: {plan['challenge']}. "
            f"Instead of guessing, they tested a new idea and looked again at {detail_c}. "
            f"This made their answer stronger and easier for {grade_label} students to understand.\n\n"
            f"When the class shared its work, {name_a} explained how the {theme} setting helped with {focus}. "
            f"{name_b} added that {plan['reflection']}.\n\n"
            f"{plan['closing']} "
            "The lesson is that careful learners do not simply repeat words. They observe, think, revise, and explain."
        )

    def _fallback_passage(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        terms = self._vocabulary_terms(theme, context, curriculum)
        return (
            f"{plan['opening']} {focus.title()} can be learned by studying examples from {context['setting']}. "
            f"The {theme} theme gives readers concrete details such as {detail_a}, {detail_b}, and {detail_c}.\n\n"
            f"A strong reader looks for the main idea first. In this passage, the main idea is that {focus} becomes clearer when students connect it to real examples. "
            f"For instance, {context['example']} shows how one detail can explain a larger concept. "
            f"Key words for this passage are {terms[0]}, {terms[1]}, and {terms[2]}.\n\n"
            f"At a {difficulty} level, students should also notice supporting details. "
            f"Supporting details answer questions like what happened, why it matters, and how the example proves the main idea. "
            f"If {plan['challenge']}, readers can use {plan['artifact']} to organize the answer.\n\n"
            f"The {theme} setting helps because it gives students something specific to imagine. "
            f"When readers can picture the example, they can explain the idea in their own words. {plan['reflection'].capitalize()}. {plan['closing']}\n\n"
            "Questions:\n"
            f"1. What is the main idea of the passage?\n"
            f"2. Which {theme} detail gives the strongest evidence? Explain why.\n"
            f"3. What does the word {terms[0]} help you understand in this passage?\n"
            f"4. How would the passage change if {plan['challenge']}?\n"
            "5. Write one new question a curious reader could ask next."
        )

    def _fallback_reading_comprehension(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        terms = self._vocabulary_terms(theme, context, curriculum)
        return (
            f"Passage:\n"
            f"{plan['opening']} Students can understand {focus} by reading about {context['setting']}. "
            f"In this setting, {detail_a}, {detail_b}, and {detail_c} all give useful clues. "
            f"One example is {context['example']}. This example helps readers see how a small detail can support a bigger idea. "
            f"Readers should use vocabulary such as {terms[0]}, {terms[1]}, and {terms[2]} when they explain their answers.\n\n"
            f"Good readers do more than find words on a page. They ask what the passage is mostly about, which details support it, and why the information matters. "
            f"One useful question is: {plan['question']} "
            f"At a {difficulty} level, students should explain their answers with evidence from the passage.\n\n"
            f"The {theme} theme makes the passage easier to understand because it gives readers a clear setting. "
            f"When students connect the setting to {focus}, they can remember the lesson and use the new vocabulary correctly. "
            f"The best responses also show that {plan['reflection']}. {plan['closing']}\n\n"
            "Questions:\n"
            "1. What is the passage mostly about?\n"
            f"2. Which detail from the {theme} setting helps readers infer the lesson?\n"
            f"3. What does {terms[1]} mean in this passage?\n"
            f"4. Why is evidence important when answering {plan['question'].lower()}\n"
            "5. What opinion can you support with one detail from the passage?\n\n"
            "Answer Key:\n"
            f"1. It is mostly about understanding {focus} through a {theme} example.\n"
            f"2. Answers may include {detail_a}, {detail_b}, or {detail_c}, with a reason.\n"
            f"3. It should be explained using the sentence and the {theme} example.\n"
            "4. Evidence shows where an answer comes from and why it is reasonable.\n"
            "5. Answers may vary, but they should include an opinion and one supporting detail."
        )

    def _fallback_book_summary(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        terms = self._vocabulary_terms(theme, context, curriculum)
        name_a, name_b = plan["names"]
        return (
            f"{plan['opening']} In the fictional book The Careful Class Project, {name_a}, {name_b}, and their classmates study {focus} through a {theme} activity. "
            f"The story begins in {context['setting']}, where the students notice {detail_a} and become curious.\n\n"
            f"The main characters collect evidence, discuss {detail_b}, and learn that quick answers are not always correct. "
            f"The central conflict is that {plan['challenge']}. "
            f"The author repeats important vocabulary, including {terms[0]}, {terms[1]}, and {terms[2]}, to help readers track the lesson.\n\n"
            f"By the middle of the book, the students use teamwork to compare notes and test a better idea. "
            f"They discover that {context['example']} can explain the problem in a clear way, especially when they use {plan['artifact']}.\n\n"
            f"The book ends with the class presenting what it learned about {detail_c}. "
            f"Its message is that {focus} becomes meaningful when students use observation, evidence, and clear language. {plan['closing']}"
        )

    def _fallback_poem(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        return (
            f"In the {theme} light I see,\n"
            f"{detail_a.title()} waiting quietly.\n"
            f"I ask a question, look once more,\n"
            f"And find {detail_b} to explore.\n\n"
            f"A careful clue can help me know\n"
            f"How ideas connect and grow.\n"
            f"{detail_c.title()} helps my answer start,\n"
            f"With {focus} in my mind and heart."
        )

    def _fallback_letter(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        terms = self._vocabulary_terms(theme, context, curriculum)
        name_a = plan["names"][0]
        return (
            "Dear Friend,\n\n"
            f"{plan['opening']} Today our class learned about {focus} through a {theme} activity. "
            f"We imagined {context['setting']} and used details like {detail_a} and {detail_b} to explain our thinking.\n\n"
            f"My favorite part was learning from this example: {context['example']}. "
            f"It showed me that a clear example can make a difficult idea easier to understand. "
            f"I also practiced the words {terms[0]}, {terms[1]}, and {terms[2]} in my {plan['artifact']}.\n\n"
            f"At the end, we talked about {detail_c} and wrote one careful sentence with evidence. "
            f"Our teacher reminded us that {plan['reflection']}.\n\n"
            f"{plan['closing']} I think this helped me become a better reader and writer.\n\n"
            f"Your friend,\n{name_a}"
        )

    def _fallback_subject_topic(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        terms = self._vocabulary_terms(theme, context, curriculum)
        return (
            f"{plan['opening']} Students can study {focus} through {context['setting']}. "
            f"The most useful details are {detail_a}, {detail_b}, and {detail_c}.\n\n"
            f"The key idea is that {focus} becomes easier to understand when students connect it to one clear example. "
            f"For this lesson, the example is {context['example']}. "
            f"The vocabulary focus includes {terms[0]}, {terms[1]}, and {terms[2]}.\n\n"
            f"At a {difficulty} level, students should describe the topic, support their answer with evidence, and explain why the evidence matters. "
            f"A useful guiding question is: {plan['question']}\n\n"
            f"For practice, students can complete a {plan['artifact']}. First, state the main idea. Second, give one detail from the theme. Third, explain how the detail supports the main idea. {plan['closing']}"
        )

    def _fallback_biography(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        terms = self._vocabulary_terms(theme, context, curriculum)
        name_a, name_b = plan["names"]
        return (
            f"{plan['opening']} {name_a} Rao is a fictional learner whose work connects to {focus}. "
            f"As a child, she became curious while exploring {context['setting']}.\n\n"
            f"She first noticed {detail_a} and asked why it mattered. "
            f"Later, she studied {detail_b} and learned to record observations carefully. "
            f"Her notebooks used words such as {terms[0]}, {terms[1]}, and {terms[2]} so her ideas stayed precise.\n\n"
            f"{name_a}'s important contribution was helping {name_b} and other classmates explain {context['example']}. "
            f"She used clear words, patient practice, and evidence that {grade_label} students could understand.\n\n"
            f"At a {difficulty} level, her life story teaches that learning grows through curiosity, revision, and responsible choices. "
            f"Her example also shows why {detail_c} can make {theme} lessons more meaningful. {plan['closing']}"
        )

    def _fallback_sketch(self, focus, theme, context, grade_label, difficulty, curriculum, plan):
        detail_a, detail_b, detail_c = self._details(context)
        action = self._sketch_action(curriculum)
        labels = self._sketch_labels(curriculum, [detail_a, detail_b, detail_c])
        return (
            f"Sketch prompt: Draw a clear {theme} scene from {context['setting']} that shows {focus}. "
            f"Include {detail_a}, {detail_b}, and one main object that students can {action}. "
            f"The sketch should answer this question: {plan['question']}\n\n"
            "Steps:\n"
            f"1. Start with the main shape using simple lines that fit a {grade_label} worksheet.\n"
            f"2. Add two theme details: {detail_a} and {detail_b}.\n"
            f"3. Add one evidence detail that shows {detail_c}.\n"
            f"4. Keep open spaces so students can trace, label, or color the sketch neatly.\n\n"
            f"Labels: {labels}.\n\n"
            f"Learning caption: This sketch helps students notice evidence, use theme vocabulary, and explain {focus} at a {difficulty} level."
        )

    def _variation_plan(self, job, variant_number: int = 1) -> dict[str, object]:
        """Select a stable-but-different plan for each job run and variant."""
        key = f"{job.job_id}:{job.grade.value}:{job.topic.value}:{job.theme.value}:{variant_number}"
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        index = int(digest[:8], 16) % len(self.VARIATION_PLANS)
        detail_index = int(digest[8:16], 16) % len(self.FRESH_DETAILS)
        plan = dict(self.VARIATION_PLANS[index])
        plan["fresh_detail"] = self.FRESH_DETAILS[detail_index]
        plan["opening"] = f"{plan['fresh_detail'].capitalize()} gives this worksheet a new starting point"
        return plan

    def _build_content_brief(self, job) -> str:
        """Combine topic type, theme, and difficulty into a useful generation brief."""
        subject = self._subject_phrase(job)
        focus = self._focus_phrase(job)
        theme = job.theme.value.replace("-", " ")
        article = self._theme_article(theme)
        grade_label = job.grade.value.replace("-", " ")
        language = job.language.value
        learning_tasks = self._learning_tasks(job)
        vocabulary_guidance = self._grade_language_guidance(job)
        plan = self._variation_plan(job)
        target_lines = self._target_line_range(job)
        target_words = self._target_word_range(job)
        bloom_tasks = self.BLOOM_TASKS.get(job.metadata.get("comprehension_level", "") if job.metadata else "", "")
        return (
            f"- Content type: {job.topic.value.replace('-', ' ')}\n"
            f"- Grade: {grade_label}\n"
            f"- Difficulty level: {job.difficulty_level.value}\n"
            f"- Language: {language}\n"
            f"- Theme/setting: {theme}\n"
            f"- Central subject: {subject}\n"
            f"- Lesson focus: {focus}\n"
            f"- Learning tasks: {learning_tasks}\n"
            f"- Vocabulary guidance: {vocabulary_guidance}\n"
            f"- Target printable length: fill about 95-100% of {target_lines} handwriting lines, roughly {target_words} words, without padding\n"
            f"- Cognitive skill mix: {bloom_tasks or 'include recall, understanding, application, reasoning, and one creative or opinion-based moment when appropriate'}\n"
            f"- Fresh generation angle: use {plan['scenario']} with {plan['artifact']}; answer the question '{plan['question']}'; include the challenge '{plan['challenge']}'; include {plan['fresh_detail']}\n"
            f"- Uniqueness guidance: use a concrete scenario, named examples, and theme-specific observable details; avoid generic filler and repeated sentence frames\n"
            "- Style rules: vary openings and endings; mix short, medium, and long sentences; avoid phrases like 'In conclusion', 'Overall', 'This shows that', 'We should', 'I like', and 'There was once'\n"
            "- Internal review before final answer: revise silently until vocabulary, length, originality, educational objective, and grade fit are all strong\n"
            f"- Context: create a {job.difficulty_level.value} {job.topic.value.replace('-', ' ')} in {article} {theme} setting\n"
            "- Requirement: generate original educational content from the content type, grade, difficulty, language, and theme; include concrete facts, examples, or observable details; do not use CSV keywords; do not add a title or extra heading."
        )

    def _subject_phrase(self, job) -> str:
        """Create a natural subject phrase from topic, difficulty, and theme."""
        theme = job.theme.value.replace("-", " ")
        article = self._theme_article(theme)
        topic = job.topic.value.replace("-", " ")
        difficulty = job.difficulty_level.value

        return f"{difficulty} {topic} in {article} {theme} theme"

    def _focus_phrase(self, job) -> str:
        """Create a lesson focus from topic, theme, grade, and difficulty."""
        topic = job.topic.value.replace("-", " ")
        theme = job.theme.value.replace("-", " ")
        article = self._theme_article(theme)
        if job.topic == Topic.SUBJECT_TOPIC:
            return f"{theme} concepts for {job.grade.value.replace('-', ' ')} students"
        if job.topic == Topic.SKETCH:
            return f"sketching and labeling {theme} ideas for {job.grade.value.replace('-', ' ')} students"
        return f"{topic} skills through {article} {theme} context"

    def _theme_context(self, theme: str) -> dict[str, object]:
        """Return instructional context for the selected theme."""
        return self.THEME_CONTEXT.get(theme, self.THEME_CONTEXT["neutral"])

    def _details(self, context: dict[str, object]) -> tuple[str, str, str]:
        """Return three stable details for generated content."""
        details = list(context["details"])
        while len(details) < 3:
            details.append(details[-1] if details else "clear examples")
        return details[0], details[1], details[2]

    def _theme_article(self, theme: str) -> str:
        """Return a readable indefinite article for theme phrases."""
        return "an" if theme[:1].lower() in {"a", "e", "i", "o", "u"} else "a"

    def _grade_language_guidance(self, job) -> str:
        """Return grade-aware vocabulary guidance for prompts."""
        grade_order = {
            "pre-k": "basic",
            "kg": "basic",
            "grade-1": "basic",
            "grade-2": "basic-plus",
            "grade-3": "intermediate",
            "grade-4": "intermediate",
            "grade-5": "intermediate",
            "grade-6": "upper-intermediate",
            "grade-7": "upper-intermediate",
            "grade-8": "advanced",
            "grade-9": "advanced",
            "grade-10": "advanced",
        }
        level = grade_order.get(job.grade.value, "intermediate")
        return self.VOCABULARY_GUIDANCE[level]

    def _vocabulary_terms(self, theme: str, context: dict[str, object], curriculum: CurriculumContext) -> list[str]:
        """Choose vocabulary that fits the grade band and theme."""
        details = [str(detail) for detail in context["details"]]
        base_terms = {
            "basic": ["look", "notice", "tell"],
            "basic-plus": ["observe", "compare", "detail"],
            "intermediate": ["evidence", "pattern", "support"],
            "upper-intermediate": ["analyze", "relationship", "conclusion"],
            "advanced": ["interpret", "evaluate", "significance"],
        }
        terms = base_terms.get(curriculum.vocabulary_level, base_terms["intermediate"])
        if curriculum.vocabulary_level in {"basic", "basic-plus"}:
            return (details + terms)[:3]
        return (terms + details)[:3]

    def _ensure_elaborative_content(
        self,
        content: str,
        focus: str,
        theme: str,
        context: dict[str, object],
        difficulty: str,
        curriculum: CurriculumContext,
        plan: dict[str, object],
        job,
    ) -> str:
        """Add a grade-fit elaboration block if fallback text is too thin."""
        word_count = len(content.split())
        minimum_words = self._target_word_bounds(job, curriculum)[0]
        if word_count >= minimum_words:
            return content

        terms = self._vocabulary_terms(theme, context, curriculum)
        expansions = [
            (
                f"A strong response about {focus} should include one observation, one reason, and one memorable detail. "
                f"In a {theme} context, students can use {terms[0]}, {terms[1]}, and {terms[2]} to explain what they see and why it matters."
            ),
            (
                f"Another way to think about the lesson is to compare two clues from {context['setting']}. "
                f"One clue may name the topic, but the stronger clue explains how {plan['fresh_detail']} changes the answer."
            ),
            (
                f"At a {difficulty} level, the writing should connect the example to the lesson instead of only naming the topic. "
                f"The response becomes more useful when it shows that {plan['reflection']}."
            ),
            (
                f"A final classroom task could ask students to add one sentence, one label, or one question in a margin. "
                f"That small addition turns the worksheet into practice for vocabulary, observation, and independent thinking."
            ),
        ]
        expanded = content
        for paragraph in expansions:
            if len(expanded.split()) >= minimum_words:
                break
            expanded = f"{expanded}\n\n{paragraph}"
        return expanded

    def _polish_content(self, content: str) -> str:
        """Remove common AI-like phrases and tighten accidental repetition."""
        polished = content
        for phrase, replacement in self.BANNED_AI_PHRASES.items():
            polished = polished.replace(phrase, replacement)
        polished = polished.replace("  ", " ")
        return polished.strip()

    def _target_line_range(self, job) -> str:
        return {
            "short": "8-10",
            "medium": "15-20",
            "long": "25-30",
        }.get(job.content_length.value, "15-20")

    def _target_word_range(self, job) -> str:
        low, high = self._target_word_bounds(job, None)
        return f"{low}-{high}"

    def _target_word_bounds(self, job, curriculum: CurriculumContext | None) -> tuple[int, int]:
        line_bounds = {
            "short": (8, 10),
            "medium": (15, 20),
            "long": (25, 30),
        }.get(job.content_length.value, (15, 20))
        font_chars = {
            "small": 76,
            "medium": 64,
            "large": 48,
        }.get(job.font_size.value, 64)
        avg_word_length = (curriculum.average_word_length if curriculum else 6) + 1
        low = int((line_bounds[0] * font_chars) / avg_word_length * 0.72)
        high = int((line_bounds[1] * font_chars) / avg_word_length * 0.98)
        if job.grade.value in {"pre-k", "kg", "grade-1"}:
            low = min(low, 80)
            high = min(high, 120)
        return max(55, low), max(80, high)

    def _learning_tasks(self, job) -> str:
        """Describe the expected learning behavior for the content type."""
        tasks = {
            Topic.ESSAY: "explain a main idea with supporting details and a short conclusion",
            Topic.SHORT_STORY: "follow a beginning, middle, ending, and lesson",
            Topic.PASSAGE_WRITING: "read for main idea, details, and short answers",
            Topic.BOOK_SUMMARY: "identify characters, problem, evidence, and message",
            Topic.POEM: "practice rhythm, imagery, vocabulary, and simple rhyme",
            Topic.LETTER_WRITING: "use greeting, body, closing, and a clear purpose",
            Topic.READING_COMPREHENSION: "answer literal and evidence-based questions",
            Topic.SUBJECT_TOPIC: "learn key facts, vocabulary, and one practice task",
            Topic.BIOGRAPHY: "identify traits, challenges, contributions, and evidence",
            Topic.SKETCH: "draw, trace, label, and explain visible details",
        }
        return tasks.get(job.topic, tasks[Topic.SUBJECT_TOPIC])

    def _sketch_action(self, curriculum: CurriculumContext) -> str:
        """Choose sketch interaction based on curriculum maturity."""
        if curriculum.max_sentence_length <= 8:
            return "trace and color"
        if curriculum.comprehension_level == "literal":
            return "copy and label"
        if curriculum.comprehension_level == "analytical":
            return "label with evidence notes"
        return "draw and label"

    def _sketch_labels(self, curriculum: CurriculumContext, details: list[str]) -> str:
        """Return a grade-appropriate label list for sketch activities."""
        label_count = 2 if curriculum.max_sentence_length <= 8 else 3
        labels = details[:label_count]
        if curriculum.comprehension_level == "analytical":
            labels.append("evidence")
        return ", ".join(labels)
