from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from decimal import Decimal
from apps.transactions.models import Transaction
from apps.transactions.serializers import TransactionSerializer
from core.permissions import IsAnalyst
from core.responses import success_response
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

@extend_schema(
    parameters=[],
    description='Returns overall financial summary for the current user.'
)
class SummaryView(APIView):
    """ GET /api/analytics/summary/ """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        transactions = Transaction.objects.filter(user=request.user)
        total_income = (
            transactions.filter(transaction_type='income').aggregate(total=Sum('amount'))['total']
        ) or Decimal('0.00')

        total_expenses = (
            transactions.filter(transaction_type='expense').aggregate(total=Sum('amount'))['total']
        ) or Decimal('0.00')

        return success_response(data={
            'total_income': total_income,
            'total_expenses': total_expenses,
            'net_balance': total_income - total_expenses,
            'transaction_count': transactions.count(),
            'income_count': transactions.filter(transaction_type='income').count(),
            'expense_count': transactions.filter(transaction_type='expense').count(),
        })
    
@extend_schema(
    parameters=[
        OpenApiParameter(
            name='transaction_type',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Filter by type.',
            enum=['income', 'expense']   
        ),
    ],
    description='Category-wise breakdown. Analyst only.'
)
class CategoryBreakdownView(APIView):
    """
    GET /api/analytics/by-category/
    Analyst only.
    Shows how much was spent/earned per category.
    """
    permission_classes = [IsAnalyst]

    def get(self, request):
        transaction_type = request.query_params.get('transaction_type')

        transactions = Transaction.objects.filter(
            user=request.user,
            category__isnull=False,    # excluding uncategorized transactions
        )

        if transaction_type in ('income', 'expense'):
            transactions = transactions.filter(transaction_type=transaction_type)

        breakdown = (
            transactions.values(
                'category__id',
                'category__name',
                'category__category_type',
            ).annotate(
                total=Sum('amount'),
                count=Count('id'),
            ).order_by('-total')
        )

        # Calculating grand total to compute percentages
        grand_total = transactions.aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')

        result = []
        for item in breakdown:
            total = item['total'] or Decimal('0.00')
            percentage = (
                round((total / grand_total) * 100, 2)
                if grand_total > 0 else 0
            )
            result.append({
                'category_id': item['category__id'],
                'category_name': item['category__name'],
                'category_type': item['category__category_type'],
                'total': total,
                'transaction_count': item['count'],
                'percentage_of_total': percentage,
            })

        return success_response(data={
            'grand_total': grand_total,
            'breakdown': result,
        })
    
@extend_schema(
    parameters=[
        OpenApiParameter(
            name='year',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Filter by year e.g. 2026.',
        ),
    ],
    description='Month-by-month income vs expense breakdown. Analyst only.'
)
class MonthlyBreakdownView(APIView):
    """
    GET /api/analytics/monthly/
    Analyst only.
    """
    permission_classes = [IsAnalyst]

    def get(self, request):
        year = request.query_params.get('year')

        transactions = Transaction.objects.filter(user=request.user)

        if year:
            try:
                transactions = transactions.filter(date__year=int(year))
            except ValueError:
                pass

        ## I am Using TruncMonth to truncate the date to the first of the month
        ## so 2026-02-15 and 2026-02-28 both become 2026-02-01
        ## This lets us GROUP BY month
        monthly_data = (
            transactions.annotate(month=TruncMonth('date')).values('month', 'transaction_type')
            .annotate(total=Sum('amount'))
            .order_by('month')
        )

        # The raw query gives us flat rows like:
        # { month: 2026-02-01, transaction_type: income,  total: 5000 }
        # here i'm reshaping it into one object per month with both values
        monthly_map = {}
        for row in monthly_data:
            month_key = row['month'].strftime('%Y-%m')
            if month_key not in monthly_map:
                monthly_map[month_key] = {
                    'month': month_key,
                    'income': Decimal('0.00'),
                    'expenses': Decimal('0.00'),
                }
            if row['transaction_type'] == 'income':
                monthly_map[month_key]['income'] = row['total']
            else:
                monthly_map[month_key]['expenses'] = row['total']

        # Adding net for each month and converting it to sorted list
        result = []
        for month_data in monthly_map.values():
            month_data['net'] = month_data['income'] - month_data['expenses']
            result.append(month_data)

        result.sort(key=lambda x: x['month'])

        return success_response(data={
            'months': result,
            'total_months': len(result),
        })

@extend_schema(
    parameters=[
        OpenApiParameter(
            name='limit',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Number of transactions to return. Default 10, max 50.',
        ),
    ],
    description='Returns the most recent transactions for the current user.'
)   
class RecentActivityView(APIView):
    """
    GET /api/analytics/recent/
    Available to all users.
    """
    permission_classes = [IsAnalyst]

    def get(self, request):
        limit = request.query_params.get('limit', 10)
        try:
            limit = min(int(limit), 50)  
        except ValueError:
            limit = 10

        recent = (
            Transaction.objects.filter(user=request.user).select_related('category')
            .order_by('-date', '-created_at')[:limit]
        )

        return success_response(data={
            'transactions': TransactionSerializer(recent, many=True).data,
            'count': recent.count(),
        })