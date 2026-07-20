import click
from faker import Faker
from sqlalchemy.exc import IntegrityError
from .extensions import db
from .models import Contact

def register_cli(app):
    @app.cli.command("seed")
    @click.option("--n", default=30, help="Number of contacts to create")
    def seed(n):
        fake = Faker()
        created = 0
        for __ in range(n):
            c = Contact(
                name=fake.name(),
                email=fake.unique.email().lower(),
                phone=fake.phone_number(),
            )
            db.session.add(c)
            try:
                db.session.commit()
                created += 1
            except IntegrityError:
                db.session.rollback()
        
        click.echo(f"Seeded {created} contacts.")