"""
Unit tests for utils/validator.py - ValidationHelper class.
Tests validation methods for username, password, and email.
Only covers implemented functionality (excludes TODO methods).
"""

import pytest
from utils.validator import ValidationHelper


class TestValidateUsername:
    """Tests for validate_username static method."""

    # Valid username tests
    def test_valid_username_lowercase(self, validator):
        """Verify lowercase alphabetic username is valid."""
        assert validator.validate_username("johndoe") is True

    def test_valid_username_with_numbers(self, validator):
        """Verify alphanumeric username is valid."""
        assert validator.validate_username("john123") is True

    def test_valid_username_with_underscore(self, validator):
        """Verify username with underscore is valid."""
        assert validator.validate_username("john_doe") is True

    def test_valid_username_uppercase(self, validator):
        """Verify uppercase letters in username are valid."""
        assert validator.validate_username("JOHNDOE") is True

    def test_valid_username_mixed_case(self, validator):
        """Verify mixed case username is valid."""
        assert validator.validate_username("JohnDoe123") is True

    def test_valid_username_minimum_length_3(self, validator):
        """Verify username with exactly 3 characters (minimum) is valid."""
        assert validator.validate_username("abc") is True

    def test_valid_username_maximum_length_20(self, validator):
        """Verify username with exactly 20 characters (maximum) is valid."""
        assert validator.validate_username("a" * 20) is True

    def test_valid_username_all_numbers(self, validator):
        """Verify all-numeric username is valid if 3+ chars."""
        assert validator.validate_username("12345") is True

    def test_valid_username_starts_with_underscore(self, validator):
        """Verify username starting with underscore is valid."""
        assert validator.validate_username("_username") is True

    # Invalid username tests - length violations
    def test_invalid_username_too_short_2_chars(self, validator):
        """Verify username with 2 characters is invalid."""
        assert validator.validate_username("ab") is False

    def test_invalid_username_too_short_1_char(self, validator):
        """Verify single character username is invalid."""
        assert validator.validate_username("a") is False

    def test_invalid_username_too_long_21_chars(self, validator):
        """Verify username with 21 characters is invalid."""
        assert validator.validate_username("a" * 21) is False

    def test_invalid_username_too_long_50_chars(self, validator):
        """Verify very long username is invalid."""
        assert validator.validate_username("a" * 50) is False

    # Invalid username tests - empty/null
    def test_invalid_username_empty_string(self, validator):
        """Verify empty string username is invalid."""
        assert validator.validate_username("") is False

    def test_invalid_username_none(self, validator):
        """Verify None username is invalid."""
        assert validator.validate_username(None) is False

    # Invalid username tests - wrong characters
    def test_invalid_username_with_space(self, validator):
        """Verify username containing space is invalid."""
        assert validator.validate_username("john doe") is False

    def test_invalid_username_with_at_symbol(self, validator):
        """Verify username with @ symbol is invalid."""
        assert validator.validate_username("john@doe") is False

    def test_invalid_username_with_hyphen(self, validator):
        """Verify username with hyphen is invalid."""
        assert validator.validate_username("john-doe") is False

    def test_invalid_username_with_period(self, validator):
        """Verify username with period is invalid."""
        assert validator.validate_username("john.doe") is False

    def test_invalid_username_with_hash(self, validator):
        """Verify username with hash is invalid."""
        assert validator.validate_username("john#doe") is False

    def test_invalid_username_leading_space(self, validator):
        """Verify username with leading space is invalid."""
        assert validator.validate_username(" johndoe") is False

    def test_invalid_username_trailing_space(self, validator):
        """Verify username with trailing space is invalid."""
        assert validator.validate_username("johndoe ") is False

    # Invalid username tests - wrong type
    def test_invalid_username_integer_type(self, validator):
        """Verify integer type input is invalid."""
        assert validator.validate_username(12345) is False

    def test_invalid_username_list_type(self, validator):
        """Verify list type input is invalid."""
        assert validator.validate_username(["john"]) is False

    def test_invalid_username_dict_type(self, validator):
        """Verify dict type input is invalid."""
        assert validator.validate_username({"name": "john"}) is False


class TestValidatePassword:
    """Tests for validate_password static method."""

    # Valid password tests
    def test_valid_password_minimum_length_6(self, validator):
        """Verify password with exactly 6 characters (minimum) is valid."""
        assert validator.validate_password("123456") is True

    def test_valid_password_7_chars(self, validator):
        """Verify password longer than minimum is valid."""
        assert validator.validate_password("1234567") is True

    def test_valid_password_long(self, validator):
        """Verify very long password is valid."""
        assert validator.validate_password("a" * 100) is True

    def test_valid_password_with_special_characters(self, validator):
        """Verify password with special characters is valid."""
        assert validator.validate_password("p@ss!w0rd") is True

    def test_valid_password_with_spaces(self, validator):
        """Verify password with spaces is valid (if 6+ chars)."""
        assert validator.validate_password("pass word") is True

    def test_valid_password_all_numbers(self, validator):
        """Verify all-numeric password is valid."""
        assert validator.validate_password("123456789") is True

    def test_valid_password_unicode(self, validator):
        """Verify Unicode password is valid if 6+ chars."""
        assert validator.validate_password("密码测试六个") is True

    # Invalid password tests - length violations
    def test_invalid_password_5_chars(self, validator):
        """Verify password with 5 characters is invalid."""
        assert validator.validate_password("12345") is False

    def test_invalid_password_1_char(self, validator):
        """Verify single character password is invalid."""
        assert validator.validate_password("a") is False

    # Invalid password tests - empty/null
    def test_invalid_password_empty_string(self, validator):
        """Verify empty string password is invalid."""
        assert validator.validate_password("") is False

    def test_invalid_password_none(self, validator):
        """Verify None password is invalid."""
        assert validator.validate_password(None) is False

    # Invalid password tests - wrong type
    def test_invalid_password_integer_type(self, validator):
        """Verify integer type input is invalid."""
        assert validator.validate_password(123456) is False

    def test_invalid_password_list_type(self, validator):
        """Verify list type input is invalid."""
        assert validator.validate_password(["password"]) is False


class TestValidateEmail:
    """Tests for validate_email static method."""

    # Valid email tests
    def test_valid_email_simple(self, validator):
        """Verify simple email format is valid."""
        assert validator.validate_email("user@example.com") is True

    def test_valid_email_with_subdomain(self, validator):
        """Verify email with subdomain is valid."""
        assert validator.validate_email("user@mail.example.com") is True

    def test_valid_email_with_numbers(self, validator):
        """Verify email with numbers is valid."""
        assert validator.validate_email("user123@example.com") is True

    def test_valid_email_with_dots_in_local(self, validator):
        """Verify email with dots in local part is valid."""
        assert validator.validate_email("first.last@example.com") is True

    def test_valid_email_with_plus(self, validator):
        """Verify email with plus sign is valid."""
        assert validator.validate_email("user+tag@example.com") is True

    def test_valid_email_with_underscore(self, validator):
        """Verify email with underscore is valid."""
        assert validator.validate_email("user_name@example.com") is True

    def test_valid_email_with_hyphen_in_domain(self, validator):
        """Verify email with hyphen in domain is valid."""
        assert validator.validate_email("user@my-company.com") is True

    def test_valid_email_various_tlds(self, validator):
        """Verify various TLDs are valid."""
        assert validator.validate_email("user@example.org") is True
        assert validator.validate_email("user@example.net") is True
        assert validator.validate_email("user@example.io") is True

    def test_valid_email_long_tld(self, validator):
        """Verify long TLD is valid."""
        assert validator.validate_email("user@example.technology") is True

    def test_valid_email_country_code_tld(self, validator):
        """Verify country code TLD is valid."""
        assert validator.validate_email("user@example.co.nz") is True

    # Invalid email tests - format violations
    def test_invalid_email_no_at_symbol(self, validator):
        """Verify email without @ symbol is invalid."""
        assert validator.validate_email("userexample.com") is False

    def test_invalid_email_no_domain(self, validator):
        """Verify email without domain is invalid."""
        assert validator.validate_email("user@") is False

    def test_invalid_email_no_local_part(self, validator):
        """Verify email without local part is invalid."""
        assert validator.validate_email("@example.com") is False

    def test_invalid_email_no_tld(self, validator):
        """Verify email without TLD is invalid."""
        assert validator.validate_email("user@example") is False

    def test_invalid_email_short_tld(self, validator):
        """Verify email with single character TLD is invalid."""
        assert validator.validate_email("user@example.c") is False

    def test_invalid_email_double_at(self, validator):
        """Verify email with double @ is invalid."""
        assert validator.validate_email("user@@example.com") is False

    def test_invalid_email_space_in_local(self, validator):
        """Verify email with space in local part is invalid."""
        assert validator.validate_email("user name@example.com") is False

    def test_invalid_email_space_in_domain(self, validator):
        """Verify email with space in domain is invalid."""
        assert validator.validate_email("user@exam ple.com") is False

    def test_invalid_email_leading_space(self, validator):
        """Verify email with leading space is invalid."""
        assert validator.validate_email(" user@example.com") is False

    def test_invalid_email_trailing_space(self, validator):
        """Verify email with trailing space is invalid."""
        assert validator.validate_email("user@example.com ") is False

    # Invalid email tests - empty/null
    def test_invalid_email_empty_string(self, validator):
        """Verify empty string email is invalid."""
        assert validator.validate_email("") is False

    def test_invalid_email_none(self, validator):
        """Verify None email is invalid."""
        assert validator.validate_email(None) is False

    # Invalid email tests - wrong type
    def test_invalid_email_integer_type(self, validator):
        """Verify integer type input is invalid."""
        assert validator.validate_email(12345) is False

    def test_invalid_email_list_type(self, validator):
        """Verify list type input is invalid."""
        assert validator.validate_email(["user@example.com"]) is False
