from flask import Blueprint, render_template, request, redirect, flash, url_for
from .extensions import db
from .models import Contact, Note, Tag
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

bp  = Blueprint("main", __name__)


def _parse_tags(raw: str):
    seen = set()
    result = []
    for part in (raw or "").split(","):
        tag = part.strip().lower()
        if tag and tag not in seen:
            seen.add(tag)
            result.append(tag)
    return result

def _get_or_create_tag(name: str) -> Tag:
    t = Tag.query.filter_by(name=name).first()
    if not t:
        t = Tag(name=name)
        db.session.add(t)
    return t


@bp.get("/")
def home():
    q = (request.args.get("q") or "").strip()
    sort = request.args.get("sort", "name_asc")
    page = request.args.get("page", default=1, type=int)
    page = 1 if page is None or page < 1 else page
    per_page = 10
    query = Contact.query
    if q:
        like = f"%{q}%"
        query = query.filter(or_(
            Contact.name.ilike(like),
            Contact.email.ilike(like),
            Contact.phone.ilike(like),
        ))
    query = query.order_by(Contact.name.desc() if sort == "name_desc" else Contact.name.asc())
    contacts = query.paginate(page=page, per_page=per_page, error_out=False)
    # print(dir(contacts))
    return render_template("index2.html", contacts=contacts, q=q, sort=sort,)

@bp.get("/contacts/new")
def new_contact():
    return render_template("new.html")

@bp.post("/contacts/new")
def create_contact():
    name = (request.form.get('name') or "").strip()
    email = (request.form.get('email') or "").strip().lower()
    phone = (request.form.get('phone') or "").strip() or None
    tags_raw = request.form.get("tags") or ""

    if not name or not email:
        flash("Name and email are required", "error")
        return redirect(url_for('main.create_contact'))
    
    c = Contact(name=name, email=email, phone=phone)
    db.session.add(c)
    tag_names = _parse_tags(tags_raw)
    c.tags = [_get_or_create_tag(n) for n in tag_names]

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("Email already used", "error")
        return redirect(url_for('main.create_contact'))
    except Exception:
        db.session.rollback()
        flash("Email already used", "error")
        return redirect(url_for('main.create_contact'))

    flash("Contact Created!", "success")
    return redirect(url_for("main.home"))

@bp.get("/contacts/<int:contact_id>/edit")
def edit_contact(contact_id: int):
    contact = Contact.query.get_or_404(contact_id)
    notes = contact.notes.order_by(Note.created_at.desc()).all()
    return render_template("edit.html", contact=contact, notes=notes)

@bp.post("/contacts/<int:contact_id>/edit")
def update_contact(contact_id: int):
    contact = Contact.query.get_or_404(contact_id)
    contact.name = (request.form.get('name') or "").strip()
    contact.email = (request.form.get('email') or "").strip().lower()
    contact.phone = (request.form.get('phone') or "").strip() or None
    contact.tags_raw = request.form.get("tags") or ""
    if not contact.name or not contact.email:
        flash("Name and email are required", "error")
        return redirect(url_for('main.create_contact'))
    tag_names = _parse_tags(contact.tags_raw)
    contact.tags = [_get_or_create_tag(n) for n in tag_names]
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("Email already used", "error")
        return render_template("edit.html", contact=contact)
    except Exception:
        db.session.rollback()
        flash("Email already used", "error")
        return render_template("edit.html", contact=contact)
    flash("Contact Updated!", "success")
    return redirect(url_for("main.home"))

@bp.post("/contacts/<int:contact_id>/delete")
def delete_contact(contact_id: int):
    contact = Contact.query.get_or_404(contact_id)
    db.session.delete(contact)
    db.session.commit()
    flash("Contact Deleated!", "success")
    return redirect(url_for('main.home'))

@bp.post("/contacts/<int:contact_id>/notes")
def add_note(contact_id: int):
    contact = Contact.query.get_or_404(contact_id)
    body = (request.form.get("body") or "").strip()
    if not body:
        flash("Note cannot be empty", "error")
        return redirect(url_for('main.edit_contact', contact_id=contact_id))
    n = Note(contact=contact, body=body)
    db.session.add(n)
    db.session.commit()
    flash("Note Added", "success")
    return redirect(url_for('main.edit_contact', contact_id=contact_id))

@bp.post("/notes/<int:note_id>/delete")
def delete_note(note_id: int):
    note = Note.query.get_or_404(note_id)
    contact_id = note.contact_id
    db.session.delete(note)
    db.session.commit()
    flash("Note Removed", "success")
    return redirect(url_for("main.edit_contact", contact_id=contact_id))

@bp.get("/dev/seed")
def dev_seed():
    c = Contact(name="kd", email="kd22@ac.in", phone="1111111111")
    db.session.add(c)
    db.session.commit()
    return f"Inserted Contact"