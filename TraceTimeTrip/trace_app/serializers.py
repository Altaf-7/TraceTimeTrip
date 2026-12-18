from datetime import datetime
from rest_framework import serializers
from .analyze_intrests import PLACES_BY_CATEGORY_MAPPING

class StartLocationSerializer(serializers.Serializer):
    lat = serializers.FloatField(min_value=-90.0, max_value=90.0)
    lon = serializers.FloatField(min_value=-180.0, max_value=180.0)
    address = serializers.CharField(required=False, allow_blank=True)

class TripRequestSerializer(serializers.Serializer):
    start_location = StartLocationSerializer()
    start_time = serializers.CharField()
    end_time = serializers.CharField()
    transport_mode = serializers.ChoiceField(choices=["Driving", "Biking", "Walking"])
    interests = serializers.ListField(
        child=serializers.ChoiceField(choices=list(PLACES_BY_CATEGORY_MAPPING.keys())),
        allow_empty=False,
    )

    def validate(self, data):
        try:
            start = datetime.strptime(data['start_time'], "%I:%M %p")
            end = datetime.strptime(data['end_time'], "%I:%M %p")
        except ValueError:
            raise serializers.ValidationError(
                "Time must be in 'HH:MM AM/PM' format (e.g. '9:30 AM')."
            )

        diff_mins = (end - start).total_seconds() / 60
        if diff_mins < 60:
            raise serializers.ValidationError(
                "end_time must be at least 60 minutes after the start_time."
            )

        return data