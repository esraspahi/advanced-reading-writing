"""
Prompt definitions and genre configurations for the essay writing data collection system.
This is the single source of truth — never mutated at runtime.
When a student account is created, these prompts are copied into the student's
JSON file so the exact prompt they were shown is permanently recorded.
"""

DECISION_KEYS = [
    "organization",
    "language_use",
    "vocabulary",
    "language_mechanics",
    "rhetorical_moves",
]

DECISION_DISPLAY_NAMES = {
    "organization": "Organization (coherence and cohesion)",
    "language_use": "Language use (grammatical accuracy, syntactic complexity)",
    "vocabulary": "Vocabulary (lexical diversity)",
    "language_mechanics": "Language mechanics (spelling, punctuation, format)",
    "rhetorical_moves": "Rhetorical move-step analysis",
}

PROMPT_LANGUAGE = (
    'Copy your full essay and paste it into your AI tool (e.g. ChatGPT), then send this message:\n\n'
    '"Please give me feedback on my essay across four areas:\n'
    '1. Organization (coherence and cohesion): How well do my ideas flow and connect? '
    'Are paragraphs and sentences logically ordered and linked?\n'
    '2. Language use (grammatical accuracy, syntactic complexity): Are there grammatical errors? '
    'Is my sentence structure varied and appropriately complex?\n'
    '3. Vocabulary (lexical diversity): Am I using a varied and appropriate range of words? '
    'Are there any word choice issues?\n'
    '4. Language mechanics (spelling, punctuation, format): Are there any spelling mistakes, '
    'punctuation errors, or formatting issues?"'
)

GENRES = {
    "classification": {
        "display_name": "Classification Essay",
        "description": "Organize subjects into categories based on shared characteristics.",
        "prompt_moves": (
            'Copy your full essay and paste it into your AI tool (e.g. ChatGPT), then send this message:\n\n'
            '"Please analyze the rhetorical move-step organization of my classification essay. '
            'Specifically evaluate:\n'
            '1. Classification principle: Have I clearly stated the basis on which I am classifying?\n'
            '2. Categories: Are my categories mutually exclusive, collectively exhaustive, and clearly defined?\n'
            '3. Examples per category: Does each category have sufficient, well-chosen examples that '
            'illustrate the category distinctly?"'
        ),
    },
    "compare_contrast": {
        "display_name": "Compare and Contrast Essay",
        "description": "Examine similarities and differences between two or more subjects.",
        "prompt_moves": (
            'Copy your full essay and paste it into your AI tool (e.g. ChatGPT), then send this message:\n\n'
            '"Please analyze the rhetorical move-step organization of my compare and contrast essay. '
            'Specifically evaluate:\n'
            '1. Organizational structure: Have I consistently used block structure (all of Subject A, '
            'then all of Subject B) or point-by-point structure (comparing one aspect at a time)? '
            'Is this structure applied consistently throughout?\n'
            '2. Comparison points: Are my comparison points clearly defined, balanced between the two '
            'subjects, and analytically meaningful rather than merely descriptive?"'
        ),
    },
    "process_analysis": {
        "display_name": "Process Analysis Essay",
        "description": "Explain how a process works or how to carry out a procedure step by step.",
        "prompt_moves": (
            'Copy your full essay and paste it into your AI tool (e.g. ChatGPT), then send this message:\n\n'
            '"Please analyze the rhetorical move-step organization of my process analysis essay. '
            'Specifically evaluate:\n'
            '1. Sequential steps: Are the steps presented in a logical, chronological order with '
            'clear transitions between each stage?\n'
            '2. Essay type: Is this a directional process essay (instructions for the reader to follow) '
            'or an informational process essay (explaining how something works)? Is the purpose '
            'consistently maintained throughout?"'
        ),
    },
    "cause_effect": {
        "display_name": "Cause and Effect Essay",
        "description": "Analyze the causes and/or effects of an event, situation, or phenomenon.",
        "prompt_moves": (
            'Copy your full essay and paste it into your AI tool (e.g. ChatGPT), then send this message:\n\n'
            '"Please analyze the rhetorical move-step organization of my cause and effect essay. '
            'Specifically evaluate:\n'
            '1. Organizational pattern: Have I used chain organization (A causes B, B causes C) '
            'or block organization (all causes, then all effects)? Is this pattern applied consistently?\n'
            '2. Cause-effect relationships: Are the causal links logically explained and well-supported? '
            'Do I avoid logical fallacies such as post hoc reasoning?"'
        ),
    },
    "argumentative": {
        "display_name": "Argumentative Essay",
        "description": "Present a claim and support it with evidence, addressing counter-arguments.",
        "prompt_moves": (
            'Copy your full essay and paste it into your AI tool (e.g. ChatGPT), then send this message:\n\n'
            '"Please analyze the rhetorical move-step organization of my argumentative essay. '
            'Specifically evaluate:\n'
            '1. Hook and background: Does my introduction have an engaging hook and sufficient context?\n'
            '2. Thesis: Is my thesis clear, specific, and arguable?\n'
            '3. Evidence and arguments: Does each body paragraph have a clear claim supported by '
            'evidence and analysis?\n'
            '4. Counterargument and rebuttal: Do I fairly represent the opposing view and effectively '
            'refute it?\n'
            '5. Conclusion: Does my conclusion synthesize the argument and leave a strong impression?"'
        ),
    },
    "narrative": {
        "display_name": "Narrative Essay",
        "description": "Tell a personal or fictional story using descriptive language and a clear structure.",
        "prompt_moves": (
            'Copy your full essay and paste it into your AI tool (e.g. ChatGPT), then send this message:\n\n'
            '"Please analyze the rhetorical move-step organization of my narrative essay. '
            'Specifically evaluate:\n'
            '1. Orientation: Does my opening establish the setting, characters, and situation clearly?\n'
            '2. Rising action: Does the complication build tension effectively toward the climax?\n'
            '3. Climax: Is the climax the clear emotional or dramatic high point of the narrative?\n'
            '4. Falling action and resolution: Does the story wind down naturally and resolve satisfyingly?\n'
            '5. Reflection: Does my closing reflection convey what I learned or how I was changed?"'
        ),
    },
}
