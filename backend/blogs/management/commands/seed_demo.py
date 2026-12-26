from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from blogs.models import Category, Post

CATEGORIES = {
    "Technology": "Gadgets, software and the future of tech.",
    "Programming": "Tutorials, tips and deep dives for developers.",
    "Design": "UI/UX, typography and creative thinking.",
    "Lifestyle": "Habits, wellbeing and everyday life.",
    "Travel": "Stories and guides from around the world.",
    "Business": "Startups, careers and productivity.",
    "Education": "Learning, studying and student life.",
}

LOREM = (
    "Building something real teaches you more than any tutorial. In this article we walk through the ideas, "
    "the mistakes and the small wins that make a project worth sharing.\n\n"
    "Start small, ship early, and keep iterating. Every feature you finish gives you feedback, and every bug "
    "you fix makes you a better engineer.\n\n"
    "Remember to write tests, document your decisions and ask for code reviews. Your future self will thank you."
)

DEMO_POSTS = [
    ("Getting Started with Django REST Framework", "Programming", True),
    ("Designing a Colour System That Scales", "Design", True),
    ("Ten Habits of Productive Interns", "Business", True),
    ("Why MySQL Still Powers the Web", "Technology", False),
    ("A Weekend Guide to the Western Ghats", "Travel", False),
    ("How to Study Smarter, Not Harder", "Education", False),
    ("Morning Routines That Actually Stick", "Lifestyle", False),
]


class Command(BaseCommand):
    help = "Create the default categories. Use --with-posts to also add demo articles."

    def add_arguments(self, parser):
        parser.add_argument("--with-posts", action="store_true", help="Also create a demo author and sample posts.")

    def handle(self, *args, **options):
        for name, description in CATEGORIES.items():
            Category.objects.get_or_create(name=name, defaults={"description": description})
        self.stdout.write(self.style.SUCCESS(f"{len(CATEGORIES)} categories ready."))

        if options["with_posts"]:
            User = get_user_model()
            author, created = User.objects.get_or_create(username="demo_author", defaults={"email": "demo@example.com", "first_name": "Demo", "last_name": "Author"})
            if created:
                author.set_unusable_password()  # demo author cannot log in
                author.save()
            for title, cat, featured in DEMO_POSTS:
                if not Post.objects.filter(title=title).exists():
                    Post.objects.create(
                        author=author, title=title, category=Category.objects.get(name=cat), content=LOREM,
                        status=Post.Status.PUBLISHED, is_featured=featured,
                    )
            self.stdout.write(self.style.SUCCESS("Demo posts ready."))
