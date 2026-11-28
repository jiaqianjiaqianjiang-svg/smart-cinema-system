package cn.jjq.cinema.schedule.api;
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
@Component
public class InternalAccessFilter extends OncePerRequestFilter {
    private final String token;private final boolean development;
    public InternalAccessFilter(@Value("${SCHEDULE_SERVICE_BEARER_TOKEN:}") String token,@Value("${cinema.admin-development-enabled:false}") boolean development){this.token=token;this.development=development;}
    protected void doFilterInternal(HttpServletRequest request,HttpServletResponse response,FilterChain chain)throws IOException,ServletException{
        if(request.getRequestURI().startsWith("/internal/")){
            boolean valid=token.isBlank()?development:java.security.MessageDigest.isEqual(("Bearer "+token).getBytes(StandardCharsets.UTF_8),String.valueOf(request.getHeader("Authorization")).getBytes(StandardCharsets.UTF_8));
            if(!valid){response.setStatus(token.isBlank()?503:401);response.setContentType("application/json;charset=UTF-8");response.getWriter().write("{\"code\":"+response.getStatus()+",\"message\":\"服务间身份未配置或无效\"}");return;}
        }
        chain.doFilter(request,response);
    }
}
