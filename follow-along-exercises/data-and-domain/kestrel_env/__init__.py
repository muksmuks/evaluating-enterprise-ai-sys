"""Kestrelmark evaluation environment: HR by SQL, Boxshare and Meetings as vector databases,
CRM, Support, Chat and Code as HTTP APIs. Everything is held in memory."""
from .data import QUESTIONS, REPO, TODAY, ManifestError, load, questions, verify_manifest
from .env import TOOLS, Environment, dump_tools

__all__ = ["Environment", "ManifestError", "QUESTIONS", "REPO", "TODAY", "TOOLS", "dump_tools", "load",
           "questions", "verify_manifest"]
