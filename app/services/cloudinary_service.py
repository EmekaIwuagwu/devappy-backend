"""Cloudinary service for file uploads"""

import cloudinary
import cloudinary.uploader
from fastapi import UploadFile
from app.config import settings
from app.core.exceptions import FileUploadException
from app.utils.validators import validate_file_type, validate_file_size
from typing import Dict
import os

# Configure Cloudinary
cloudinary.config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET
)


class CloudinaryService:
    """Service for uploading files to Cloudinary"""

    @staticmethod
    async def upload_resume(file: UploadFile) -> Dict[str, str]:
        """
        Upload resume to Cloudinary

        Args:
            file: Resume file upload

        Returns:
            Dictionary with file_url, file_type, file_size, filename

        Raises:
            FileUploadException: If upload fails
        """
        try:
            # Validate file type
            validate_file_type(file.filename, settings.allowed_resume_formats_list)

            # Read file
            contents = await file.read()
            file_size = len(contents)

            # Validate file size
            validate_file_size(file_size, settings.MAX_UPLOAD_SIZE)

            # Upload to Cloudinary
            result = cloudinary.uploader.upload(
                contents,
                folder="devapply/resumes",
                resource_type="raw",
                filename_override=True,
                use_filename=True
            )

            return {
                "file_url": result['secure_url'],
                "file_type": file.filename.split('.')[-1].lower(),
                "file_size": file_size,
                "filename": file.filename,
                "public_id": result['public_id']
            }

        except Exception as e:
            raise FileUploadException(message=f"Failed to upload resume: {str(e)}")

    @staticmethod
    async def upload_profile_photo(file: UploadFile) -> str:
        """
        Upload profile photo to Cloudinary

        Args:
            file: Image file upload

        Returns:
            Cloudinary URL

        Raises:
            FileUploadException: If upload fails
        """
        try:
            # Validate file type
            validate_file_type(file.filename, settings.allowed_image_formats_list)

            # Read file
            contents = await file.read()
            file_size = len(contents)

            # Validate file size (2MB for images)
            validate_file_size(file_size, 2 * 1024 * 1024)

            # Upload to Cloudinary with transformation
            result = cloudinary.uploader.upload(
                contents,
                folder="devapply/profiles",
                transformation=[
                    {'width': 400, 'height': 400, 'crop': 'fill'},
                    {'quality': 'auto'}
                ]
            )

            return result['secure_url']

        except Exception as e:
            raise FileUploadException(message=f"Failed to upload photo: {str(e)}")

    @staticmethod
    def delete_file(public_id: str, resource_type: str = "image"):
        """
        Delete file from Cloudinary

        Args:
            public_id: Cloudinary public ID
            resource_type: Type of resource (image, raw, etc.)
        """
        try:
            cloudinary.uploader.destroy(public_id, resource_type=resource_type)
        except Exception as e:
            # Log error but don't raise exception
            print(f"Failed to delete file from Cloudinary: {str(e)}")
