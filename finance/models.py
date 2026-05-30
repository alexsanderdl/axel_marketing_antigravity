from django.db import models

class Transaction(models.Model):
    TYPE_CHOICES = [
        ('income', 'Receita (Entrada)'),
        ('expense', 'Despesa (Saída)'),
    ]
    
    CATEGORY_CHOICES = [
        ('marketing', 'Investimento Marketing'),
        ('operational', 'Custos Operacionais'),
        ('salary', 'Salários / Pró-labore'),
        ('software', 'Software / Ferramentas'),
        ('tax', 'Impostos'),
        ('other', 'Outros'),
    ]

    date = models.DateField("Data")
    amount = models.DecimalField("Valor", max_digits=12, decimal_places=2)
    transaction_type = models.CharField("Tipo", max_length=10, choices=TYPE_CHOICES, default='expense')
    category = models.CharField("Categoria", max_length=50, choices=CATEGORY_CHOICES)
    description = models.CharField("Descrição", max_length=255)
    created_at = models.DateTimeField("Criado em", auto_now_add=True)

    class Meta:
        verbose_name = "Transação"
        verbose_name_plural = "Transações"

    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.get_category_display()} - R$ {self.amount}"
