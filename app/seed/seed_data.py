"""Mock seed data: 2 quizzes x 5 questions about AI development concepts.

The correct answers live here (server-side only); they are never returned to
clients through the quiz-reading endpoints.
"""

SEED_USER = {"username": "seed_user", "email": "seed@example.com"}

SEED_QUIZZES = [
    {
        "title": "LLM & Prompt Engineering",
        "description": "Core concepts of large language models and prompt design.",
        "questions": [
            {
                "text": "In the context of large language models, what does a 'token' most closely represent?",
                "options": [
                    {"text": "A complete sentence", "is_correct": False},
                    {"text": "A sub-word unit of text", "is_correct": True},
                    {"text": "A single image pixel", "is_correct": False},
                    {"text": "A numerical model weight", "is_correct": False},
                ],
            },
            {
                "text": "What does the 'temperature' parameter control during text generation?",
                "options": [
                    {"text": "The number of layers in the model", "is_correct": False},
                    {"text": "The randomness of token sampling", "is_correct": True},
                    {"text": "The size of the context window", "is_correct": False},
                    {"text": "The learning rate during training", "is_correct": False},
                ],
            },
            {
                "text": "What is 'few-shot prompting'?",
                "options": [
                    {"text": "Providing a few examples in the prompt to guide the output", "is_correct": True},
                    {"text": "Training the model with very few epochs", "is_correct": False},
                    {"text": "Generating very short responses", "is_correct": False},
                    {"text": "Using a smaller model variant", "is_correct": False},
                ],
            },
            {
                "text": "What does the 'context window' refer to?",
                "options": [
                    {"text": "The maximum number of tokens the model can process in one go", "is_correct": True},
                    {"text": "The amount of GPU memory allocated", "is_correct": False},
                    {"text": "The number of GPUs used for inference", "is_correct": False},
                    {"text": "The batch size during training", "is_correct": False},
                ],
            },
            {
                "text": "What is a 'hallucination' in LLM output?",
                "options": [
                    {"text": "A confident but factually incorrect answer", "is_correct": True},
                    {"text": "A very low temperature setting", "is_correct": False},
                    {"text": "The process of fine-tuning", "is_correct": False},
                    {"text": "Model quantization", "is_correct": False},
                ],
            },
        ],
    },
    {
        "title": "MLOps & Model Deployment",
        "description": "Practices for operating, deploying and monitoring ML models.",
        "questions": [
            {
                "text": "What is the main purpose of a model registry?",
                "options": [
                    {"text": "To centrally store and version trained models", "is_correct": True},
                    {"text": "To store application logs", "is_correct": False},
                    {"text": "To manage user accounts", "is_correct": False},
                    {"text": "To run the application database", "is_correct": False},
                ],
            },
            {
                "text": "What does CI/CD stand for?",
                "options": [
                    {"text": "Continuous Integration / Continuous Delivery", "is_correct": True},
                    {"text": "Compute Infrastructure / Cloud Deployment", "is_correct": False},
                    {"text": "Central Index / Container Directory", "is_correct": False},
                    {"text": "Coded Inference / Calibrated Data", "is_correct": False},
                ],
            },
            {
                "text": "What is 'model drift'?",
                "options": [
                    {"text": "A degradation in model performance over time as real data changes", "is_correct": True},
                    {"text": "A reduction in the learning rate", "is_correct": False},
                    {"text": "A GPU hardware failure", "is_correct": False},
                    {"text": "The process of cleaning training data", "is_correct": False},
                ],
            },
            {
                "text": "What is a 'canary deployment'?",
                "options": [
                    {"text": "Releasing a new model to a small subset of users first", "is_correct": True},
                    {"text": "Deploying only during off-peak hours", "is_correct": False},
                    {"text": "A deployment that cannot be rolled back", "is_correct": False},
                    {"text": "Training on a single GPU", "is_correct": False},
                ],
            },
            {
                "text": "What does 'inference serving' typically mean?",
                "options": [
                    {"text": "Exposing a trained model through an API to make predictions", "is_correct": True},
                    {"text": "The initial training of the model", "is_correct": False},
                    {"text": "Labeling a new dataset", "is_correct": False},
                    {"text": "Storing raw features", "is_correct": False},
                ],
            },
        ],
    },
]
