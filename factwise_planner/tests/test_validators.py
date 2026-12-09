from uuid import uuid4

from django.test import SimpleTestCase

from factwise_planner.exceptions import ValidationError

from factwise_planner.validators import (
    parse_request,
    require_fields,
    validate_string,
    validate_uuid,
    validate_user_list,
    validate_datetime,
    validate_choice,
    validate_object
)


class ValidatorTests(SimpleTestCase):

    def test_valid_json(self):
        result = parse_request('{"name": "sahil"}')

        self.assertEqual(result["name"], "sahil")

    def test_invalid_json(self):
        with self.assertRaises(ValidationError):
            parse_request('{"name": }')

    def test_non_string_request(self):
        with self.assertRaises(ValidationError):
            parse_request({"name": "sahil"})

    def test_json_array(self):
        with self.assertRaises(ValidationError):
            parse_request('["sahil"]')

    def test_missing_field(self):
        with self.assertRaises(ValidationError):
            require_fields({}, ["name"])

    def test_valid_string(self):
        result = validate_string("sahil", "name", 64)

        self.assertEqual(result, "sahil")

    def test_empty_string(self):
        with self.assertRaises(ValidationError):
            validate_string("   ", "name", 64)

    def test_invalid_string_type(self):
        with self.assertRaises(ValidationError):
            validate_string(123, "name", 64)

    def test_string_length_boundary(self):
        result = validate_string("a" * 64, "name", 64)

        self.assertEqual(len(result), 64)

    def test_string_length_exceeded(self):
        with self.assertRaises(ValidationError):
            validate_string("a" * 65, "name", 64)

    def test_valid_uuid(self):
        user_id = uuid4()

        self.assertEqual(
            validate_uuid(str(user_id)),
            user_id
        )

    def test_invalid_uuid(self):
        with self.assertRaises(ValidationError):
            validate_uuid("invalid-id")

    def test_valid_user_list(self):
        user_ids = [str(uuid4()) for _ in range(50)]

        result = validate_user_list(user_ids)

        self.assertEqual(len(result), 50)

    def test_user_list_limit(self):
        user_ids = [str(uuid4()) for _ in range(51)]

        with self.assertRaises(ValidationError):
            validate_user_list(user_ids)

    def test_duplicate_user_ids(self):
        user_id = str(uuid4())

        with self.assertRaises(ValidationError):
            validate_user_list([user_id, user_id])

    def test_invalid_user_list_type(self):
        with self.assertRaises(ValidationError):
            validate_user_list("invalid-list")

    def test_valid_datetime(self):
        result = validate_datetime(
            "2026-12-09T10:00:00Z"
        )

        self.assertEqual(result.year, 2026)
        self.assertIsNotNone(result.tzinfo)

    def test_invalid_datetime(self):
        with self.assertRaises(ValidationError):
            validate_datetime("invalid-date")

    def test_valid_status(self):
        result = validate_choice(
            "OPEN",
            ["OPEN", "IN_PROGRESS", "COMPLETE"],
            "status"
        )

        self.assertEqual(result, "OPEN")

    def test_invalid_status(self):
        with self.assertRaises(ValidationError):
            validate_choice(
                "FINISHED",
                ["OPEN", "IN_PROGRESS", "COMPLETE"],
                "status"
            )

    def test_valid_object(self):
        result = validate_object(
            {"name": "sahil"},
            "user"
        )

        self.assertEqual(result["name"], "sahil")

    def test_invalid_object(self):
        with self.assertRaises(ValidationError):
            validate_object("invalid-object", "user")