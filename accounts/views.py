from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView

from .forms import FarmPasswordChangeForm, LoginForm, UserForm
from .models import User


class FarmLoginView(auth_views.LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class FarmPasswordChangeView(SuccessMessageMixin, auth_views.PasswordChangeView):
    template_name = "accounts/password_change.html"
    form_class = FarmPasswordChangeForm
    success_url = reverse_lazy("home")
    success_message = "Your password has been changed."
    extra_context = {"page_title": "Change password"}


class OwnerRequiredMixin(UserPassesTestMixin):
    """Account management is restricted to the farm owner."""

    def test_func(self):
        return self.request.user.is_owner


class UserListView(OwnerRequiredMixin, ListView):
    model = User
    template_name = "accounts/user_list.html"
    context_object_name = "accounts"
    paginate_by = 10
    extra_context = {"page_title": "Administrator accounts"}

    def get_queryset(self):
        qs = User.objects.all()
        q = self.request.GET.get("q", "").strip()
        role = self.request.GET.get("role", "")
        status = self.request.GET.get("status", "")
        if q:
            qs = qs.filter(Q(full_name__icontains=q) | Q(username__icontains=q) | Q(email__icontains=q))
        if role in User.Role.values:
            qs = qs.filter(role=role)
        if status in ("active", "inactive"):
            qs = qs.filter(is_active=(status == "active"))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        all_users = User.objects.all()
        ctx.update(
            q=self.request.GET.get("q", ""),
            role=self.request.GET.get("role", ""),
            status=self.request.GET.get("status", ""),
            roles=User.Role.choices,
            total_count=all_users.count(),
            active_count=all_users.filter(is_active=True).count(),
            owner_count=all_users.filter(Q(role=User.Role.OWNER) | Q(is_superuser=True)).count(),
        )
        return ctx


class UserCreateView(OwnerRequiredMixin, CreateView):
    model = User
    form_class = UserForm
    template_name = "accounts/user_form.html"
    success_url = reverse_lazy("user_list")
    extra_context = {"page_title": "Add administrator"}

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "request_user": self.request.user}

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Account '{self.object.username}' was created.")
        return response


class UserUpdateView(OwnerRequiredMixin, UpdateView):
    model = User
    form_class = UserForm
    template_name = "accounts/user_form.html"
    success_url = reverse_lazy("user_list")
    context_object_name = "account"
    extra_context = {"page_title": "Edit administrator"}

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "request_user": self.request.user}

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Account '{self.object.username}' was updated.")
        return response
