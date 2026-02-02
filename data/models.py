from sqlalchemy import Column, BigInteger, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__ = 'users'

    user_id = Column(BigInteger, primary_key=True)
    name = Column(String)
    username = Column(String)
    phone = Column(String)
    friend_id = Column(BigInteger, ForeignKey('users.user_id'), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    def __repr__(self):
        return f"<User(id={self.user_id}, name={self.name})>"

class Admin(Base):
    __tablename__ = 'admins'

    user_id = Column(BigInteger, ForeignKey('users.user_id'), primary_key=True)
    added_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Admin(user_id={self.user_id})>"

class Channel(Base):
    __tablename__ = 'channels'

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    channel_id = Column(BigInteger, unique=True, nullable=False)
    title = Column(String)
    link = Column(String)

    def __repr__(self):
        return f"<Channel(id={self.channel_id}, title={self.title})>"

class JoinRequest(Base):
    __tablename__ = 'join_requests'

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey('users.user_id'), nullable=False)
    channel_id = Column(BigInteger, nullable=False)
    requested_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<JoinRequest(user={self.user_id}, channel={self.channel_id})>"
