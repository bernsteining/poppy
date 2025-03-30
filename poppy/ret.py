class ReturnException(Exception):
    def __init__(self, message, value):
        # Call the base class constructor with the parameters it needs
        super(ReturnException, self).__init__(message)

        # Now for your custom code...
        self.value = value
