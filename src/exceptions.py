class DocumentProcessingError(Exception):
    pass


class ExtractionError(DocumentProcessingError):
    pass


class OCRUnavailableError(DocumentProcessingError):
    pass


class ValidationError(DocumentProcessingError):
    pass


class ExportError(DocumentProcessingError):
    pass
