from django.test import TestCase


from django.utils import timezone


def formatted_now() -> str:
    return timezone.localtime().strftime("%d-%m-%y-%H-%M-%S")


formatted_now()