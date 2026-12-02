from enum import Enum

class GroupByOption(str, Enum):
    verdict = "verdict"
    language = "language"
    rating = "rating"