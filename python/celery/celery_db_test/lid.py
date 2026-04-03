class LIDModel:

    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def __init__(self):
        if LIDModel._instance is not None:
            print('Error')
        self.lid_model = "this is the model"