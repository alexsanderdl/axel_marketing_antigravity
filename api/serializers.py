from rest_framework import serializers
from marketing.models import AdAccount, Campaign, DailyMetric
from sales.models import Meeting
from finance.models import Transaction

class AdAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdAccount
        fields = '__all__'

class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = '__all__'

class DailyMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyMetric
        fields = '__all__'
        read_only_fields = ('ctr', 'cpc', 'cpa', 'roas')

class MeetingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Meeting
        fields = '__all__'

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'
