

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-799df1abb0614c97af0a450fdb5633c7-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAyOTc1MDQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU4MjAwLTBhMDEtN2M3Yy1hYWU2LTEwNzdkNjc5NWFhOSJdfSwicnciOnsibnMiOlsiMDE5ZTgyMDAtMGEwMS03YzdjLWFhZTYtMTA3N2Q2Nzk1YWE5Il19fSwicmlkIjoiYWMwMWRhZjgtOWUxMy00MzQzLWJlNTQtOTllYzRhOTM2ZWU0In0.71HyvBHgqImF-enrHMRdq44f9xAIGCgcL71aHWMVXo__hF2qunnCSCYRai4hcdQa6Vgr4rPPlhczwChRcZL8Dg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

