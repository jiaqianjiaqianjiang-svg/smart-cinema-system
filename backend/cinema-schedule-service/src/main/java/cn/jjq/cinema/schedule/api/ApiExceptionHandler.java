package cn.jjq.cinema.schedule.api;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class ApiExceptionHandler {
    @ExceptionHandler({org.springframework.web.method.annotation.MethodArgumentTypeMismatchException.class,
            org.springframework.web.bind.MissingServletRequestParameterException.class})
    public ResponseEntity<Models.ApiError> invalidParameter(Exception ex) {
        return ResponseEntity.badRequest().body(new Models.ApiError(400, "请求参数类型或必填参数不合法"));
    }

    @ExceptionHandler(org.springframework.dao.DataIntegrityViolationException.class)
    public ResponseEntity<Models.ApiError> constraint(Exception ex) {
        return ResponseEntity.status(409).body(new Models.ApiError(409, "数据约束冲突，请检查名称是否重复及关联数据是否有效"));
    }

    @ExceptionHandler(ApiException.class)
    public ResponseEntity<Models.ApiError> api(ApiException ex) {
        return ResponseEntity.status(ex.status()).body(new Models.ApiError(ex.status().value(), ex.getMessage()));
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Models.ApiError> invalid(MethodArgumentNotValidException ex) {
        return ResponseEntity.badRequest().body(new Models.ApiError(400, "请求参数不合法"));
    }

    @ExceptionHandler(org.springframework.http.converter.HttpMessageNotReadableException.class)
    public ResponseEntity<Models.ApiError> unreadable(Exception ex) {
        return ResponseEntity.badRequest().body(new Models.ApiError(400, "JSON 格式或字段值不合法"));
    }
}
