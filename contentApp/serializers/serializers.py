from rest_framework import serializers
from contentApp.models import *
from app.serializers import SubjectSerializer, CurriculumSerializer
from .standards import ResponseSummarySerializer, ResponseSerializer


class ThumbnailSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Thumbnail
        fields = "__all__"


class ContentSerializer(serializers.ModelSerializer):
    languages = serializers.ListField(required=False)
    grade_levels = serializers.ListField(required=False)
    categories = serializers.ListField(required=False)
    keywords = serializers.ListField(required=False)
    quiz_config = serializers.JSONField(required=False)
    skills = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(), many=True, required=False
    )
    class Meta:
        model = Content
        fields = "__all__"
        
    def create(self, validated_data):
        if "skills" in validated_data:
            validated_data["skills"] = [ResponseSerializer(skill).data for skill in validated_data.get("skills")]
        return super().create(validated_data)
    
    
class ContentUpdateSerializer(serializers.ModelSerializer):
    languages = serializers.ListField(required=False)
    grade_levels = serializers.ListField(required=False)
    categories = serializers.ListField(required=False)
    keywords = serializers.ListField(required=False)
    quiz_config = serializers.JSONField(required=False)
    skills = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(), many=True, required=False
    )
    class Meta:
        model = Content
        fields = "__all__"
        
    def validate(self, attrs):
        if "skills" in attrs:
            attrs["skills"] = [ResponseSerializer(skill).data for skill in attrs.get("skills")]
        return attrs

class ContentUpdateResponseSerializer(serializers.ModelSerializer):
    languages = serializers.ListField(required=False)
    grade_levels = serializers.ListField(required=False)
    categories = serializers.ListField(required=False)
    keywords = serializers.ListField(required=False)
    quiz_config = serializers.JSONField(required=False)
    skills = ResponseSerializer(many=True, required=False)
    class Meta:
        model = Content
        fields = "__all__"
        
    def create(self, validated_data):
        if "skills" in validated_data:
            validated_data["skills"] = [ResponseSerializer(skill).data for skill in validated_data.get("skills")]
        return super().create(validated_data)
   


class ContentOutSerializer(serializers.ModelSerializer):
    thumbnails = serializers.SerializerMethodField()
    subject = SubjectSerializer(many=True)
    curriculum = CurriculumSerializer(many=True)
    publisher_name = serializers.SerializerMethodField()
    publisher_image = serializers.SerializerMethodField()
    publisher_profile_page_name = serializers.SerializerMethodField()
    related_contents = serializers.SerializerMethodField()

    class Meta:
        model = Content
        fields = "__all__"

    
    def get_thumbnails(self, obj):
        thumbnails = obj.thumbnails.all()

        return_list = [ {"id":str(thumbnail.id),"image":thumbnail.image.url } for thumbnail in thumbnails ]
        return return_list
    
    def get_publisher_name(self, obj):
        if obj.owner:
            name = obj.owner.name
            return name
        return None

    def get_publisher_image(self, obj):
        if obj.owner:
            image = obj.owner.publisher_photo
            return image
        return None
    
    def get_publisher_profile_page_name(self, obj):
        if obj.owner:
            owner = obj.owner
            if owner.profile_page.exists():
                return owner.profile_page.first().page_name
        return None
    
    def get_related_contents(self, obj):
            # Limit the depth of related content serialization to prevent infinite recursion
            if self.context.get('related_content_depth', 0) > 1:
                return []

            # Serialize the related contents with a higher depth value
            return ContentOutSerializer(obj.related_contents.all(), many=True, context={'related_content_depth': self.context.get('related_content_depth', 0) + 1}).data

class SchoolBuyContentSerializer(serializers.ModelSerializer):
    school = serializers.UUIDField()
    content = serializers.UUIDField()


class ContentListOutSerializer(ContentOutSerializer):
    thumbnails = serializers.SerializerMethodField()
    # skills = ResponseSerializer()
    related_contents = None

    class Meta:
        model = Content        
        # remove the content file, content snippet file and content url fields
        exclude = ('content_file', 'content_snippet_file', 'content_url', 'quiz_config')

    def get_thumbnails(self, obj):
        thumbnails = obj.thumbnails.all()

        return_list = [ {"id":str(thumbnail.id),"image":thumbnail.image.url } for thumbnail in thumbnails ]
        return return_list
    
    
    
# class AddSkillsToContentSerializer(serializers.ModelSerializer):
    
#     skills = serializers.PrimaryKeyRelatedField(
#         queryset = Skill.objects.all(), many=True
#     )
#     class Meta:
#         model = Content
#         fields = ["skills"]
    
#     def save(self, **kwargs):
#         skills = [ ResponseSummarySerializer(skill).data for skill in  self.validated_data.pop('skills')]
#         record = kwargs.get("instance")
#         record.skills = skills
#         record.save()
#         return record
        