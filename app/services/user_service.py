"""User service"""

from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserUpdate
from app.core.exceptions import NotFoundException
from typing import Optional


class UserService:
    """User service for profile management"""

    @staticmethod
    def get_user_by_id(db: Session, user_id: str) -> User:
        """
        Get user by ID

        Args:
            db: Database session
            user_id: User ID

        Returns:
            User

        Raises:
            NotFoundException: If user not found
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(message="User not found")
        return user

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """
        Get user by email

        Args:
            db: Database session
            email: User email

        Returns:
            User or None
        """
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def update_user_profile(db: Session, user_id: str, update_data: UserUpdate) -> User:
        """
        Update user profile

        Args:
            db: Database session
            user_id: User ID
            update_data: Profile update data

        Returns:
            Updated user

        Raises:
            NotFoundException: If user not found
        """
        user = UserService.get_user_by_id(db, user_id)

        # Update fields that are provided
        update_dict = update_data.model_dump(exclude_unset=True)

        for field, value in update_dict.items():
            setattr(user, field, value)

        db.commit()
        db.refresh(user)

        return user

    @staticmethod
    def update_profile_photo(db: Session, user_id: str, photo_url: str) -> User:
        """
        Update user profile photo

        Args:
            db: Database session
            user_id: User ID
            photo_url: Cloudinary URL of uploaded photo

        Returns:
            Updated user

        Raises:
            NotFoundException: If user not found
        """
        user = UserService.get_user_by_id(db, user_id)
        user.profile_photo_url = photo_url

        db.commit()
        db.refresh(user)

        return user

    @staticmethod
    def delete_profile_photo(db: Session, user_id: str) -> User:
        """
        Delete user profile photo

        Args:
            db: Database session
            user_id: User ID

        Returns:
            Updated user

        Raises:
            NotFoundException: If user not found
        """
        user = UserService.get_user_by_id(db, user_id)
        user.profile_photo_url = None

        db.commit()
        db.refresh(user)

        return user
