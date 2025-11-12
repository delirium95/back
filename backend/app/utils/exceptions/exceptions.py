from fastapi import HTTPException, status


class UserNotExistException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "User does not exist")


class UnMatchedPasswordException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Passwords do not match")


class InvalidIdException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Invalid id")


class DublicateMailException(HTTPException):
    def __init__(self):
        super().__init__(
            status.HTTP_400_BAD_REQUEST, "User with this email already exists"
        )


class DublicateCompanyException(HTTPException):
    def __init__(self):
        super().__init__(
            status.HTTP_400_BAD_REQUEST, "Company with this name already exists"
        )


class CompanyNotExistException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Company does not exist")


class WrongOwnerException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Wrong owner")


class HiddenCompanyException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Company is hidden")


class WrongReceiverException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Wrong receiver")


class WrongInvitationTypeException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Wrong invitation type")


class WrongSenderException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Wrong sender")


class WrongInvitationException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Wrong invitation")


class WrongRequestException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Wrong request")


class WrongMembershipException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Wrong membership")


class WrongPermissionException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Wrong permission")


class QuizNotExistException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Quiz does not exist")


class QuestionNotExistException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Question does not exist")


class AnswerNotExistException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Answer does not exist")


class QuestionAlreadyExists(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Question already exists")


class AnswerAlreadyExists(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Answer already exists")


class QuizDublicateException(HTTPException):
    def __init__(self):
        super().__init__(
            status.HTTP_400_BAD_REQUEST, "Quiz with this name already exists"
        )


class ModelDoesntExistException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Model does not exist")


class AttemptDoesntBelongToUserException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Attempt does not belong to user")


class WrongActionException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "Wrong action")


class UserIsMemberException(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_400_BAD_REQUEST, "User is member")
