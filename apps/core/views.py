from django.views.generic import TemplateView


class IndexView(TemplateView):
    def get_template_names(self):
        if self.request.user.is_authenticated:
            return ["core/dashboard.html"]
        return ["core/landing.html"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Если пользователь не авторизован — возвращаем пустой контекст без запросов к БД
        if not self.request.user.is_authenticated:
            return context

        # Собираем статистику строго для текущего аккаунта
        return context
