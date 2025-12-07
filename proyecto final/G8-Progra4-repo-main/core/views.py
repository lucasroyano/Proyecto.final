import json

from django.urls import reverse
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Sum, Count

from django.core.exceptions import ObjectDoesNotExist
from .models import Item, OrderItem, Order, Payment, Category, UserProfile, Review, Coupon
from .forms import UserProfileForm, ReviewForm, CouponForm
from .utils import render_to_pdf

# =========================
# HELPERS
# =========================
def get_active_order(user):
    try:
        return Order.objects.get(user=user, ordered=False)
    except Order.DoesNotExist:
        return None

# =========================
# HOME / PRODUCT
# =========================
class HomeView(View):
    def get(self, request, *args, **kwargs):
        # Filter by Category
        category_slug = request.GET.get('category')
        if category_slug:
            items = Item.objects.filter(category__slug=category_slug)
        else:
            items = Item.objects.all()

        categories = Category.objects.filter(is_active=True)
        
        return render(request, 'home.html', {
            'object_list': items,
            'categories': categories
        })


class LoginView(View):
    def get(self, request, *args, **kwargs):
        # Si ya está autenticado, redirigir al home
        if request.user.is_authenticated:
            return redirect('core:home')
        return render(request, 'account/login.html')


class ProductDetailView(View):
    def get(self, request, slug, *args, **kwargs):
        item = get_object_or_404(Item, slug=slug)
        reviews = Review.objects.filter(item=item).order_by('-created_at')
        form = ReviewForm()
        return render(request, 'product.html', {
            'object': item,
            'reviews': reviews,
            'form': form
        })

    def post(self, request, slug, *args, **kwargs):
        item = get_object_or_404(Item, slug=slug)
        if not request.user.is_authenticated:
            messages.error(request, "Debes iniciar sesión para dejar una reseña.")
            return redirect('core:product', slug=slug)

        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.item = item
            review.save()
            messages.success(request, "¡Tu reseña ha sido publicada!")
            return redirect('core:product', slug=slug)
        
        # If form invalid, re-render
        reviews = Review.objects.filter(item=item).order_by('-created_at')
        return render(request, 'product.html', {
            'object': item,
            'reviews': reviews,
            'form': form
        })


# =========================
# CART
# =========================
class OrderSummaryView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        try:
            order = Order.objects.get(user=request.user, ordered=False)
            context = {
                'order': order,
                'couponform': CouponForm(),
                'DISPLAY_COUPON_FORM': True
            }
            return render(request, 'order_summary.html', context)
        except Order.DoesNotExist:
            messages.error(request, "No tenés un pedido activo")
            return redirect("core:home")


class AddCouponView(View):
    def post(self, request, *args, **kwargs):
        form = CouponForm(request.POST or None)
        if form.is_valid():
            try:
                code = form.cleaned_data.get('code')
                order = Order.objects.get(user=request.user, ordered=False)
                coupon = Coupon.objects.get(code=code)
                
                if coupon.active:
                    order.coupon = coupon
                    order.save()
                    messages.success(request, "Cupón agregado exitosamente.")
                    return redirect("core:order-summary")
                else:
                    messages.error(request, "Este cupón ya no es válido.")
                    return redirect("core:order-summary")
                    
            except ObjectDoesNotExist: # Need to import ObjectDoesNotExist or catch general Exception
                messages.info(request, "Este cupón no existe.")
                return redirect("core:order-summary")
        return redirect("core:order-summary")


class DownloadBudgetView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        try:
            order = Order.objects.get(user=request.user, ordered=False)
            context = {
                'order': order,
                'today': timezone.now(),
            }
            pdf = render_to_pdf('budget_pdf.html', context)
            if pdf:
                response = HttpResponse(pdf, content_type='application/pdf')
                filename = f"Presupuesto_{order.id}_{timezone.now().strftime('%Y%m%d')}.pdf"
                content = f"attachment; filename={filename}"
                response['Content-Disposition'] = content
                return response
            return HttpResponse("Not found")
        except Order.DoesNotExist:
            messages.error(request, "No tenés un pedido activo")
            return redirect("core:home")


class DashboardView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.is_staff

    def get(self, request, *args, **kwargs):
        # Metrics
        total_income = Payment.objects.aggregate(Sum('amount'))['amount__sum'] or 0.0
        total_orders = Order.objects.filter(ordered=True).count()
        pending_orders = Order.objects.filter(ordered=True, being_delivered=False, received=False).count()
        
        # Recent Orders
        recent_orders = Order.objects.filter(ordered=True).order_by('-ordered_date')[:10]
        
        # Chart Data
        from datetime import timedelta
        today = timezone.now()
        chart_labels = []
        chart_data = []
        
        for i in range(6, -1, -1):
            date = today - timedelta(days=i)
            day_start = date.replace(hour=0, minute=0, second=0)
            day_end = date.replace(hour=23, minute=59, second=59)
            
            day_sales = Payment.objects.filter(timestamp__range=(day_start, day_end)).aggregate(Sum('amount'))['amount__sum'] or 0
            chart_labels.append(date.strftime("%d/%m"))
            chart_data.append(day_sales)

        context = {
            'total_income': total_income,
            'total_orders': total_orders,
            'pending_orders': pending_orders,
            'recent_orders': recent_orders,
            'chart_labels': json.dumps(chart_labels),
            'chart_data': json.dumps(chart_data),
        }
        return render(request, 'dashboard.html', context)


# =========================
# PAYMENT (MercadoPago)
# =========================
class PaymentView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        order = get_active_order(request.user)
        if not order or order.items.count() == 0:
            messages.error(request, "No tenés un pedido activo.")
            return redirect('core:order-summary')

        try:
            from .services import MercadoPagoService
            service = MercadoPagoService()
            # Generar email único para evitar conflictos de "auto-compra" o caché de MP
            # Generar email único para evitar conflictos de "auto-compra" o caché de MP
            import time
            unique_email = f"test_buyer_{int(time.time())}@test.com"
            payer_email = unique_email
            print(f"DEBUG: Generando preferencia con email único: {payer_email}")

            payment_data = service.create_preference(order, payer_email)
            
            # Registrar Payment localmente
            payment = Payment.objects.create(
                mercadopago_id=payment_data["preference_id"],
                user=request.user,
                amount=payment_data["amount"],
            )
            order.payment = payment
            order.save()

            return redirect(payment_data["init_point"])
            
            # context = {
            #     'preference_id': payment_data["preference_id"],
            #     'mp_public_key': settings.MERCADOPAGO_PUBLIC_KEY,
            #     'order': order,
            #     'amount': payment_data["amount"],
            # }
            # return render(request, 'payment.html', context)

        except Exception as e:
            messages.error(request, f"Error procesando el pago: {str(e)}")
            return redirect('core:order-summary')





# =========================
# WEBHOOK
# =========================
class MercadoPagoWebhookView(View):
    @csrf_exempt
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
            from .services import MercadoPagoService
            service = MercadoPagoService()

            payment_id = data.get('data', {}).get('id') or data.get('id')
            if not payment_id:
                return JsonResponse({"error": "Missing payment id"}, status=400)

            info = service.get_payment_info(payment_id)
            payment = Payment.objects.filter(mercadopago_id=str(payment_id)).first()

            if not payment:
                return JsonResponse({"error": "Payment not found"}, status=404)

            if info.get("status") == "approved":
                payment.amount = info.get("transaction_amount", payment.amount)
                payment.save()

                order = Order.objects.filter(payment=payment).first()
                if order:
                    order.ordered = True
                    order.ordered_date = timezone.now()
                    order.save()

            return JsonResponse({"status": "ok"})

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

# =========================
# RESULT VIEWS
# =========================
class PaymentSuccessView(View):
    def get(self, request, *args, **kwargs):
        messages.success(request, "Pago aprobado, gracias por tu compra.")
        return redirect('core:order-summary')

class PaymentPendingView(View):
    def get(self, request, *args, **kwargs):
        messages.warning(request, "Pago pendiente.")
        return redirect('core:order-summary')

class PaymentFailureView(View):
    def get(self, request, *args, **kwargs):
        messages.error(request, "Pago rechazado.")
        return redirect('core:order-summary')

# =========================
# ADD / REMOVE CART
# =========================
@login_required
def add_to_cart(request, slug):
    item = get_object_or_404(Item, slug=slug)
    order_item, _ = OrderItem.objects.get_or_create(item=item, user=request.user, ordered=False)
    order = Order.objects.filter(user=request.user, ordered=False).first()

    if order:
        if order.items.filter(item__slug=item.slug).exists():
            order_item.quantity += 1
            order_item.save()
        else:
            order.items.add(order_item)
    else:
        order = Order.objects.create(user=request.user)
        order.items.add(order_item)

    messages.success(request, "Producto agregado.")
    return redirect('core:order-summary')

@login_required
def remove_from_cart(request, slug):
    item = get_object_or_404(Item, slug=slug)
    order = Order.objects.filter(user=request.user, ordered=False).first()

    if order and order.items.filter(item__slug=item.slug).exists():
        oi = OrderItem.objects.filter(item=item, user=request.user, ordered=False).first()
        order.items.remove(oi)
        oi.delete()
        messages.info(request, "Producto eliminado.")
    else:
        messages.warning(request, "No está en el carrito.")

    return redirect('core:order-summary')

@login_required
def remove_single_item_from_cart(request, slug):
    item = get_object_or_404(Item, slug=slug)
    order = Order.objects.filter(user=request.user, ordered=False).first()

    if order and order.items.filter(item__slug=item.slug).exists():
        oi = OrderItem.objects.filter(item=item, user=request.user, ordered=False).first()
        if oi.quantity > 1:
            oi.quantity -= 1
            oi.save()
        else:
            order.items.remove(oi)
            oi.delete()
        messages.info(request, "Carrito actualizado.")
    else:
        messages.warning(request, "No está en el carrito.")

    return redirect('core:order-summary')


# =========================
# USER PROFILE
# =========================
class ProfileView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        return render(request, 'profile.html', {'profile': profile})


class ProfileEditView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        form = UserProfileForm(instance=profile)
        return render(request, 'profile_edit.html', {'form': form})
    
    def post(self, request, *args, **kwargs):
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        
        if form.is_valid():
            form.save()
            messages.success(request, "Perfil actualizado correctamente.")
            return redirect('core:profile')
        
        return render(request, 'profile_edit.html', {'form': form})


