"""Comprehensive logging configuration for audit trails."""

import logging
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any


class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields if present
        if hasattr(record, "dicom_path"):
            log_data["dicom_path"] = record.dicom_path
        if hasattr(record, "request_id"):
            log_data["request_id"] = record.request_id
        if hasattr(record, "pipeline_step"):
            log_data["pipeline_step"] = record.pipeline_step
        
        return json.dumps(log_data)


class AuditLoggerAdapter(logging.LoggerAdapter):
    """Logger adapter for audit trail logging."""
    
    def process(self, msg: str, kwargs: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
        """Add audit context to log messages."""
        extra = kwargs.setdefault("extra", {})
        if "dicom_path" not in extra and hasattr(self, "dicom_path"):
            extra["dicom_path"] = getattr(self, "dicom_path", None)
        if "request_id" not in extra and hasattr(self, "request_id"):
            extra["request_id"] = getattr(self, "request_id", None)
        if "pipeline_step" not in extra and hasattr(self, "pipeline_step"):
            extra["pipeline_step"] = getattr(self, "pipeline_step", None)
        return msg, kwargs


def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    json_format: bool = False,
    audit_log_file: Optional[str] = None,
) -> None:
    """
    Setup comprehensive logging configuration.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional path to log file
        json_format: If True, use JSON formatting (for production)
        audit_log_file: Optional path to separate audit log file
    """
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    
    # Remove existing handlers
    root_logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    
    if json_format:
        console_formatter = JSONFormatter()
    else:
        console_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)  # File gets all logs
        
        if json_format:
            file_formatter = JSONFormatter()
        else:
            file_formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(module)s - %(funcName)s:%(lineno)d - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            )
        
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)
    
    # Audit log handler (separate file for compliance)
    if audit_log_file:
        audit_path = Path(audit_log_file)
        audit_path.parent.mkdir(parents=True, exist_ok=True)
        
        audit_handler = logging.FileHandler(audit_log_file)
        audit_handler.setLevel(logging.INFO)  # Audit log gets INFO and above
        
        # Audit log always uses JSON format for structured data
        audit_formatter = JSONFormatter()
        audit_handler.setFormatter(audit_formatter)
        
        # Create separate logger for audit trail
        audit_logger = logging.getLogger("audit")
        audit_logger.addHandler(audit_handler)
        audit_logger.setLevel(logging.INFO)
        audit_logger.propagate = False  # Don't propagate to root logger
    
    logging.info(f"Logging configured: level={log_level}, json_format={json_format}")


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


def get_audit_logger() -> logging.Logger:
    """
    Get the audit logger for compliance logging.
    
    Returns:
        Audit logger instance
    """
    return logging.getLogger("audit")

