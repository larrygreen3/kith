from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
import uuid
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    contacts = relationship("Contact", back_populates="user")

class Contact(Base):
    __tablename__ = "contacts"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String, unique=True, index=True, nullable=False, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    avatar = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    cadence = Column(Integer, default=30) # Review frequency in days
    last_contacted_at = Column(DateTime(timezone=True), nullable=True)
    

    user = relationship("User", back_populates="contacts")
    interactions = relationship("Interaction", back_populates="contact", cascade="all, delete-orphan", lazy="selectin")
    attachments = relationship("Attachment", back_populates="contact", cascade="all, delete-orphan", lazy="selectin")

    # Extended fields
    company = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    website = Column(String, nullable=True)
    address = Column(Text, nullable=True)
    birthday = Column(DateTime(timezone=True), nullable=True)
    tags = Column(String, nullable=True) # Comma-separated tags
    preferences = Column(JSON, default={}) # Likes, dislikes, etc.

    # Relations where this contact is the source
    relations_source = relationship("ContactRelation", 
                                    foreign_keys="[ContactRelation.source_id]", 
                                    back_populates="source_contact",
                                    cascade="all, delete-orphan")
                                    
    # Relations where this contact is the target
    relations_target = relationship("ContactRelation", 
                                    foreign_keys="[ContactRelation.target_id]", 
                                    back_populates="target_contact",
                                    cascade="all, delete-orphan")

class ContactRelation(Base):
    __tablename__ = "contact_relations"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("contacts.id"), nullable=False)
    target_id = Column(Integer, ForeignKey("contacts.id"), nullable=False)
    type = Column(String, nullable=False) # e.g. "manager", "spouse", "colleague"
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    source_contact = relationship("Contact", foreign_keys=[source_id], back_populates="relations_source")
    target_contact = relationship("Contact", foreign_keys=[target_id], back_populates="relations_target")

class Interaction(Base):
    __tablename__ = "interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    contact_id = Column(Integer, ForeignKey("contacts.id"), nullable=False)
    type = Column(String, nullable=False) # meeting, call, message, note
    content = Column(Text, nullable=False)
    date = Column(DateTime(timezone=True), default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    contact = relationship("Contact", back_populates="interactions")

class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True)
    contact_id = Column(Integer, ForeignKey("contacts.id"), nullable=False)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    content_type = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    contact = relationship("Contact", back_populates="attachments")

