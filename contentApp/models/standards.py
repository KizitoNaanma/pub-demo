import uuid
from typing import Any, Optional

from django.db import models

from contentApp import schemas
from includes.schemas import CreatorSchema


class StandardCommonModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    created_by: CreatorSchema = models.JSONField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by: CreatorSchema = models.JSONField(blank=True, null=True)
    sequence: schemas.SequenceSchema = models.JSONField(blank=True, null=True)

    class Meta:
        abstract = True

    def set_default_sequence_with_label(
        self, number: Optional[int], label: Optional[str]
    ):
        if number:
            self.sequence = {"number": number, "label": label}
            return

        count = self.__class__.objects.count()
        self.sequence = {"number": count + 1, "label": label or f"{count + 1}"}


class Standard(StandardCommonModel):
    def save(self, *args: Any, **kwargs: Any) -> None:
        if self.pk is None:
            self.set_default_sequence_with_label(None, self.name)
        return super().save(*args, **kwargs)


class Grade(StandardCommonModel):
    standard: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)


class Subject(StandardCommonModel):
    grade: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    standard: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)


class Theme(StandardCommonModel):
    subject: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    grade: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    standard: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)


class Unit(StandardCommonModel):
    subject: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    grade: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    standard: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    theme: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)


class Skill(StandardCommonModel):
    objectives = models.JSONField(blank=True, null=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    prompt = models.CharField(max_length=255, blank=True, null=True)
    unit: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    subject: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    grade: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    standard: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
    theme: schemas.StandardCommonSchema = models.JSONField(blank=True, null=True)
