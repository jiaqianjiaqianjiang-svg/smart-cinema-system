package cn.jjq.cinema.schedule.api;

import jakarta.servlet.*;
import jakarta.servlet.http.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import java.io.IOException;

/** Closed until explicit isolated development mode; replace with the group's Security integration. */
@Component
public class DevelopmentAccessFilter extends OncePerRequestFilter {
    private final boolean development;
    public DevelopmentAccessFilter(@Value("${cinema.admin-development-enabled:false}") boolean development) {
        this.development = development;
    }
    @Override protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
            FilterChain chain) throws ServletException, IOException {
        if (request.getRequestURI().startsWith("/api/admin/") && !development) {
            response.setStatus(503);
            response.setContentType("application/json;charset=UTF-8");
            response.getWriter().write("{\"code\":503,\"message\":\"管理接口未接入认证；仅隔离开发模式可启用\"}");
            return;
        }
        chain.doFilter(request,response);
    }
}
