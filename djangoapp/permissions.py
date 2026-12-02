from .models import UserProfile


def get_user_role(user):
    """Return the application role; Django superusers are always admins."""
    if not user.is_authenticated:
        return None

    # Older accounts may predate the profile-image migration or profile signal.
    # Ensure a profile row exists before shared templates read user.profile.
    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={"role": UserProfile.Role.ADMIN if user.is_superuser else UserProfile.Role.CUSTOMER},
    )
    return UserProfile.Role.ADMIN if user.is_superuser else profile.role


def can_add_spares(user):
    return get_user_role(user) in {
        UserProfile.Role.ADMIN,
        UserProfile.Role.STAFF,
    }


def can_manage_spare(user, spare):
    """Admins can manage every item; Staff can manage only their own items."""
    role = get_user_role(user)
    if role == UserProfile.Role.ADMIN:
        return True
    if role == UserProfile.Role.STAFF:
        return spare.owner_id == user.pk
    return False


def role_label(user):
    role = get_user_role(user)
    return dict(UserProfile.Role.choices).get(role, "Guest")


def is_document_admin(user):
    """Administrators can manage every private or shared document."""
    return get_user_role(user) == UserProfile.Role.ADMIN


def can_view_document(user, document):
    """Private documents are restricted to their owner and administrators."""
    return (
        is_document_admin(user)
        or document.owner_id == user.pk
        or document.visibility == "shared"
    )


def can_manage_document(user, document):
    """Upload owners can manage their own files; admins can manage all files."""
    return is_document_admin(user) or document.owner_id == user.pk
