import pandas as pd
from rest_framework import serializers

from contentApp import models
from includes import utils


class StandardMinimalResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Standard
        fields = ["sequence", "name", "id"]


class GradeMinimalResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Grade
        fields = ["sequence", "id", "name"]


class SubjectMinimalResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Subject
        fields = ["sequence", "id", "name"]


class ThemeMinimalResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Theme
        fields = ["sequence", "id", "name"]


class UnitMinimalResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Unit
        fields = ["sequence", "id", "name"]


class SkillMinimalResponseSerializer(serializers.ModelSerializer):
    unit = UnitMinimalResponseSerializer()
    theme = ThemeMinimalResponseSerializer()

    class Meta:
        model = models.Skill
        fields = ["sequence", "id", "name", "unit", "code", "objectives", "theme"]


class ResponseSerializer(serializers.Serializer):
    """Response serializer
    for standard, grade, subject, unit, skill
    """

    id = serializers.CharField(required=False)
    name = serializers.CharField(required=False)
    sequence = serializers.JSONField(required=False)
    objectives = serializers.JSONField(required=False)
    code = serializers.CharField(required=False, allow_null=True)
    theme = serializers.JSONField(required=False)
    unit = serializers.JSONField(required=False)
    subject = serializers.JSONField(required=False)
    grade = serializers.JSONField(required=False)
    standard = serializers.JSONField(required=False)


class ResponseSummarySerializer(serializers.Serializer):
    """Response serializer
    for standard, grade, subject, unit, skill
    """

    id = serializers.CharField()
    name = serializers.CharField()


class SequenceSerializer(serializers.Serializer):
    number = serializers.IntegerField()
    label = serializers.CharField()


class StandardRequestSerializer(serializers.ModelSerializer):
    sequence = SequenceSerializer()

    class Meta:
        model = models.Standard
        fields = ["name", "sequence"]

    def save(self, **kwargs):
        created_by = utils.get_user_tracker_dict(kwargs.get("user"))

        instance = self.Meta.model.objects.create(
            created_by=created_by, **self.validated_data
        )
        return instance


class GradeRequestSerializer(serializers.ModelSerializer):
    standard = serializers.PrimaryKeyRelatedField(
        queryset=models.Standard.objects.all()
    )
    sequence = SequenceSerializer()

    class Meta:
        model = models.Grade
        fields = ["name", "standard", "sequence"]

    def save(self, **kwargs):
        created_by = utils.get_user_tracker_dict(kwargs.get("user"))

        instance = self.Meta.model.objects.create(
            created_by=created_by,
            standard=ResponseSummarySerializer(
                self.validated_data.pop("standard")
            ).data,
            **self.validated_data,
        )
        return instance


class SubjectRequestSerializer(serializers.ModelSerializer):
    standard = serializers.PrimaryKeyRelatedField(
        queryset=models.Standard.objects.all()
    )

    grade = serializers.PrimaryKeyRelatedField(queryset=models.Grade.objects.all())
    sequence = SequenceSerializer()

    class Meta:
        model = models.Subject
        fields = ["name", "sequence", "grade", "standard"]

    def save(self, **kwargs):
        created_by = utils.get_user_tracker_dict(kwargs.get("user"))

        instance = self.Meta.model.objects.create(
            created_by=created_by,
            standard=ResponseSummarySerializer(
                self.validated_data.pop("standard")
            ).data,
            grade=ResponseSummarySerializer(self.validated_data.pop("grade")).data,
            **self.validated_data,
        )
        return instance


class ThemeRequestSerializer(serializers.ModelSerializer):
    subject = serializers.PrimaryKeyRelatedField(queryset=models.Subject.objects.all())

    grade = serializers.PrimaryKeyRelatedField(queryset=models.Grade.objects.all())

    standard = serializers.PrimaryKeyRelatedField(
        queryset=models.Standard.objects.all()
    )

    sequence = SequenceSerializer()

    class Meta:
        model = models.Unit
        fields = ["name", "sequence", "subject", "grade", "standard"]

    def save(self, **kwargs):
        created_by = utils.get_user_tracker_dict(kwargs.get("user"))

        instance = self.Meta.model.objects.create(
            created_by=created_by,
            standard=ResponseSummarySerializer(
                self.validated_data.pop("standard")
            ).data,
            grade=ResponseSummarySerializer(self.validated_data.pop("grade")).data,
            subject=ResponseSummarySerializer(self.validated_data.pop("subject")).data,
            **self.validated_data,
        )
        return instance


class UnitRequestSerializer(serializers.ModelSerializer):
    subject = serializers.PrimaryKeyRelatedField(queryset=models.Subject.objects.all())

    grade = serializers.PrimaryKeyRelatedField(queryset=models.Grade.objects.all())

    standard = serializers.PrimaryKeyRelatedField(
        queryset=models.Standard.objects.all()
    )
    theme = serializers.PrimaryKeyRelatedField(queryset=models.Theme.objects.all())

    sequence = SequenceSerializer()

    class Meta:
        model = models.Unit
        fields = ["name", "sequence", "subject", "grade", "standard", "theme"]

    def save(self, **kwargs):
        created_by = utils.get_user_tracker_dict(kwargs.get("user"))

        instance = self.Meta.model.objects.create(
            created_by=created_by,
            standard=ResponseSummarySerializer(
                self.validated_data.pop("standard")
            ).data,
            grade=ResponseSummarySerializer(self.validated_data.pop("grade")).data,
            subject=ResponseSummarySerializer(self.validated_data.pop("subject")).data,
            theme=ResponseSummarySerializer(self.validated_data.pop("theme")).data,
            **self.validated_data,
        )
        return instance


class SkillRequestSerializer(serializers.ModelSerializer):
    unit = serializers.PrimaryKeyRelatedField(queryset=models.Unit.objects.all())

    subject = serializers.PrimaryKeyRelatedField(queryset=models.Subject.objects.all())

    grade = serializers.PrimaryKeyRelatedField(queryset=models.Grade.objects.all())

    standard = serializers.PrimaryKeyRelatedField(
        queryset=models.Standard.objects.all()
    )
    theme = serializers.PrimaryKeyRelatedField(queryset=models.Theme.objects.all())

    sequence = SequenceSerializer()

    class Meta:
        model = models.Skill
        fields = ["name", "unit", "subject", "grade", "theme", "standard", "sequence"]

    def save(self, **kwargs):
        created_by = utils.get_user_tracker_dict(kwargs.get("user"))

        instance = self.Meta.model.objects.create(
            created_by=created_by,
            standard=ResponseSummarySerializer(
                self.validated_data.pop("standard")
            ).data,
            grade=ResponseSummarySerializer(self.validated_data.pop("grade")).data,
            subject=ResponseSummarySerializer(self.validated_data.pop("subject")).data,
            unit=ResponseSummarySerializer(self.validated_data.pop("unit")).data,
            theme=ResponseSummarySerializer(self.validated_data.pop("theme")).data,
            **self.validated_data,
        )
        return instance


class BulkSkillSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate(self, attrs):
        return super().validate(attrs)

    def save(self, **Kwargs):
        file = self.validated_data.get("file")
        file_name = file.name.replace(".xlsx", "").strip()
        subject_name, standard = utils.extract_and_remove_parentheses(file_name)

        if standard:
            standard_obj, created = models.Standard.objects.get_or_create(name=standard)
            if created:
                standard_obj.set_default_sequence_with_label(None, standard_obj.name)
                standard_obj.save()
        else:
            standard_obj, _ = models.Standard.objects.get_or_create(
                name="Slate Merged Curriculum"
            )

        # Variables
        result = {
            "subject_count": 0,
            "skill_count": 0,
            "grade_count": 0,
            "unit_count": 0,
            "theme_count": 0,
        }

        workbook = pd.ExcelFile(file)
        standard_data = ResponseSerializer(standard_obj).data

        # loop through sheets
        for i in range(len(workbook.sheet_names)):
            # get or create grade
            if len(workbook.sheet_names) == 1:
                sheet = workbook.sheet_names[i]
                loaded_sheet_df = pd.read_excel(file, sheet)
                for i, row in loaded_sheet_df.iterrows():
                    grade_name, theme, unit, code, skill, objectives, prompt = row

                    grade_obj, created = models.Grade.objects.get_or_create(
                        name=grade_name, standard=standard_data
                    )
                    if created:
                        grade_obj.set_default_sequence_with_label(
                            int(utils.extract_first_number(sheet.strip()) or str(i)), f"{sheet}"
                        )
                        grade_obj.save()
                        result["grade_count"] += 1

                    grade_data = ResponseSerializer(grade_obj).data

                    # create or get subject instance
                    subject_obj, created = models.Subject.objects.get_or_create(
                        name=subject_name, standard=standard_data, grade=grade_data
                    )
                    if created:
                        subject_obj.set_default_sequence_with_label(
                            i, subject_name[0].upper()
                        )
                        subject_obj.save()
                        result["subject_count"] += 1

                    subject_data = ResponseSerializer(subject_obj).data

                    theme, created = models.Theme.objects.get_or_create(
                        name=theme,
                        subject=subject_data,
                        grade=grade_data,
                        standard=standard_data,
                    )
                    if created:
                        theme.set_default_sequence_with_label(i + 1, f"{i + 1}")
                        theme.save()
                        result["theme_count"] += 1

                    theme_data = ResponseSerializer(theme).data

                    # get or create unit
                    unit_obj, created = models.Unit.objects.get_or_create(
                        name=unit,
                        subject=subject_data,
                        theme=theme_data,
                        grade=grade_data,
                        standard=standard_data,
                    )
                    if created:
                        unit_obj.set_default_sequence_with_label(i + 1, f"{i + 1}")
                        unit_obj.save()
                        result["unit_count"] += 1

                    unit_data = ResponseSerializer(unit_obj).data

                    skill_obj, created = models.Skill.objects.get_or_create(
                        name=skill,
                        unit=unit_data,
                        subject=subject_data,
                        grade=grade_data,
                        prompt=prompt,
                        standard=standard_data,
                        objectives=objectives
                        if isinstance(objectives, str)
                        else str(objectives),
                        code=code,
                    )
                    if created:
                        skill_obj.set_default_sequence_with_label(i + 1, f"{i + 1}")
                        skill_obj.save()
                        result["skill_count"] += 1

            else:
                sheet = workbook.sheet_names[i]
                grade_name = "YEAR " + sheet.strip()

                grade_obj, created = models.Grade.objects.get_or_create(
                    name=grade_name, standard=standard_data
                )
                if created:
                    grade_obj.set_default_sequence_with_label(
                        int(utils.extract_first_number(sheet.strip()) or str(i)), f"{sheet}"
                    )
                    grade_obj.save()
                    result["grade_count"] += 1

                grade_data = ResponseSerializer(grade_obj).data

                # create or get subject instance
                subject_obj, created = models.Subject.objects.get_or_create(
                    name=subject_name, standard=standard_data, grade=grade_data
                )
                if created:
                    subject_obj.set_default_sequence_with_label(
                        None, subject_name[0].upper()
                    )
                    subject_obj.save()
                    result["subject_count"] += 1

                subject_data = ResponseSerializer(subject_obj).data

                # open sheet
                loaded_sheet_df = pd.read_excel(file, sheet)
                for i, row in loaded_sheet_df.iterrows():
                    theme, unit, code, skill, objectives = row

                    theme, created = models.Theme.objects.get_or_create(
                        name=theme,
                        subject=subject_data,
                        grade=grade_data,
                        standard=standard_data,
                    )
                    if created:
                        theme.set_default_sequence_with_label(i + 1, f"{i + 1}")
                        theme.save()
                        result["theme_count"] += 1

                    theme_data = ResponseSerializer(theme).data

                    # get or create unit
                    unit_obj, created = models.Unit.objects.get_or_create(
                        name=unit,
                        subject=subject_data,
                        theme=theme_data,
                        grade=grade_data,
                        standard=standard_data,
                    )
                    if created:
                        unit_obj.set_default_sequence_with_label(i + 1, f"{i + 1}")
                        unit_obj.save()
                        result["unit_count"] += 1

                    unit_data = ResponseSerializer(unit_obj).data

                    skill_obj, created = models.Skill.objects.get_or_create(
                        name=skill,
                        unit=unit_data,
                        subject=subject_data,
                        grade=grade_data,
                        standard=standard_data,
                        objectives=objectives
                        if isinstance(objectives, str)
                        else str(objectives),
                        code=code,
                    )
                    if created:
                        skill_obj.set_default_sequence_with_label(i + 1, f"{i + 1}")
                        skill_obj.save()
                        result["skill_count"] += 1

        return result


# //Response serializer


# Serializer for Sequence JSON field
class SequenceSerializer(serializers.Serializer):
    number = serializers.IntegerField()
    label = serializers.CharField()


# Serializer for Standard model
class StandardSerializer(serializers.ModelSerializer):
    sequence = SequenceSerializer(required=False)

    class Meta:
        model = models.Standard
        fields = ["id", "name", "sequence"]


# Serializer for Grade model
class GradeSerializer(serializers.ModelSerializer):
    sequence = SequenceSerializer(required=False)
    standard = ResponseSummarySerializer()

    class Meta:
        model = models.Grade
        fields = ["id", "name", "sequence"]


# Serializer for Subject model
class SubjectSerializer(serializers.ModelSerializer):
    sequence = SequenceSerializer(required=False)
    grade = ResponseSummarySerializer()
    standard = ResponseSummarySerializer()
    skill_count = serializers.SerializerMethodField()  # Custom field for skill_count

    class Meta:
        model = models.Subject
        fields = ["id", "name", "sequence", "grade", "standard", "skill_count"]

    # Method to calculate skill_count
    def get_skill_count(self, obj):
        return models.Skill.objects.filter(subject__id=obj.id).count()


# Serializer for the Unit model
class UnitSerializer(serializers.ModelSerializer):
    sequence = SequenceSerializer(required=False)
    subject = ResponseSummarySerializer()
    grade = ResponseSummarySerializer()
    standard = ResponseSummarySerializer()

    class Meta:
        model = models.Unit
        fields = ["id", "name", "sequence", "subject", "grade", "standard"]


# Serializer for the Skill model
class SkillSerializer(serializers.ModelSerializer):
    sequence = SequenceSerializer(required=False)
    unit = ResponseSummarySerializer()
    subject = ResponseSummarySerializer()
    grade = ResponseSummarySerializer()
    standard = ResponseSummarySerializer()

    class Meta:
        model = models.Skill
        fields = ["id", "name", "sequence", "unit", "subject", "grade", "standard"]
