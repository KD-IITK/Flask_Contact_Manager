from .extensions import db

contact_tags = db.Table(
    "contact_tags",
    db.Column("contact_id", db.Integer, db.ForeignKey("contact.id") ,primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tag.id"), primary_key=True)
)


class Contact(db.Model):
    __tablename__ = "contact"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(30), nullable=False)

    notes = db.relationship(
        "Note",
        backref="contact",
        lazy="dynamic",
        cascade="all, delete-orphan"
    )

    tags = db.relationship(
        "Tag",
        secondary=contact_tags,
        backref=db.backref("contact", lazy="dynamic")
    )
    def __repr__(self) -> str:
        return f"<Contact {self.id} {self.name}>"
    
class Note(db.Model):
    __tablename__ = "note"
    id = db.Column(db.Integer, primary_key=True)
    contact_id = db.Column(db.Integer, db.ForeignKey('contact.id'), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

class Tag(db.Model):
    __tablename__ = "tag"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), unique=True, nullable=False)
