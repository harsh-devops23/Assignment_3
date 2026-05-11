package logparser;

/**
 * LogParserException.java
 *
 * Signals a recoverable error during log-file parsing — for example,
 * a missing file or an unrecognised severity level.
 */
public class LogParserException extends Exception {

    public LogParserException(String msg) {
        super(msg);
    }

    public LogParserException(String msg, Throwable cause) {
        super(msg, cause);
    }
}
