from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

# 1. Set up the Router
# This creates the API endpoints for your frontend/dashboard to fetch data
router = DefaultRouter()

# Register ViewSets (API Endpoints)
router.register(r'alumni', views.AlumniViewSet, basename='alumni')
router.register(r'students', views.StudentViewSet, basename='student')
router.register(r'organizations', views.OrganizationViewSet, basename='organization')
router.register(r'years', views.AcademicYearViewSet, basename='academicyear')
router.register(r'classes', views.ClassViewSet, basename='class')
router.register(r'sections', views.SectionViewSet, basename='section')
router.register(r'configurations', views.FormConfigViewSet, basename='formconfig')

urlpatterns = [
    # --- PUBLIC URLs ---
    # The Landing Page at http://127.0.0.1:8000/
    path('', views.landing_page, name='landing_page'),
    
    # Registration Forms
    path('register/', views.alumni_form_view, name='alumni_form'),
    path('student/register/', views.student_registration, name='student_registration'),
    
    # HTMX/Dynamic Dropdown helper
    path('get-options/', views.load_options, name='get_options'),

    # --- CUSTOM ADMIN UI URLs ---
    path('portal/login/', views.admin_login_view, name='custom_login'),
    path('portal/dashboard/', views.admin_dashboard_view, name='custom_dashboard'),
    
    # --- STUDENT MANAGEMENT URLs (Portal side) ---
    path('portal/students/', views.admin_student_list, name='admin_student_list'),
    path('portal/students/add/', views.student_add, name='student_add'),
    path('portal/students/edit/<int:student_id>/', views.student_edit, name='student_edit'),
    path('portal/students/import/', views.bulk_import_students, name='bulk_import_students'),
    path('portal/students/move/<int:student_id>/', views.move_student_to_alumni, name='move_student_to_alumni'),

    # --- API URLs ---
    # This includes all the router URLs defined above (api/alumni/, api/students/, etc.)
    path('api/', include(router.urls)),

    # --- AUTHENTICATION URLs ---
    # Used by the custom dashboard to get JWT tokens
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]