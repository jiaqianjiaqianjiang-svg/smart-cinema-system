package cn.jjq.cinema.schedule;

import org.junit.jupiter.api.*;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.context.ApplicationContext;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import com.nimbusds.jose.jwk.source.ImmutableSecret;
import java.time.Instant;
import java.util.*;
import org.slf4j.MDC;
import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

/** Tests the actual peer components without replacing their rules. Blockers are explicitly asserted. */
@SpringBootTest(properties={"spring.datasource.url=jdbc:h2:mem:actualMember2;MODE=MySQL;DB_CLOSE_DELAY=-1",
    "cinema.security-mode=member2-compat","cinema.admin-development-enabled=true",
    "cinema.security.issuer=compat-test","cinema.security.audience=cinema-main-api","cinema.security.token-ttl-seconds=1800",
    "cinema.security.allowed-origins=http://localhost:5173"})
@AutoConfigureMockMvc
class Member2ActualCompatibilityTest {
    static final String SECRET=UUID.randomUUID().toString()+UUID.randomUUID(),SERVICE=UUID.randomUUID().toString();
    @DynamicPropertySource static void properties(DynamicPropertyRegistry r){r.add("cinema.security.jwt-secret",()->SECRET);r.add("SCHEDULE_SERVICE_BEARER_TOKEN",()->SERVICE);}
    @Autowired MockMvc mvc;@Autowired ApplicationContext context;
    String jwt(String role){
        // Ephemeral test fixture only. Production member3 has no login or JWT signer.
        var encoder=new NimbusJwtEncoder(new ImmutableSecret<>(SECRET.getBytes(java.nio.charset.StandardCharsets.UTF_8)));
        var claims=JwtClaimsSet.builder().issuer("compat-test").audience(List.of("cinema-main-api")).subject("1").issuedAt(Instant.now()).expiresAt(Instant.now().plusSeconds(300)).claim("roles",List.of(role)).build();
        return encoder.encode(JwtEncoderParameters.from(JwsHeader.with(MacAlgorithm.HS256).build(),claims)).getTokenValue();
    }
    @Test void actualDecoderAndAdminBridgeRunOnBoot329()throws Exception{
        assertEquals("3.2.9",org.springframework.boot.SpringBootVersion.getVersion());assertNotNull(context.getBean(edu.cinema.security.CinemaSecurityAutoConfiguration.class));
        mvc.perform(get("/api/admin/movies")).andExpect(status().isUnauthorized());
        mvc.perform(get("/api/admin/movies").header("Authorization","Bearer "+jwt("USER"))).andExpect(status().isForbidden());
        mvc.perform(get("/api/admin/movies").header("Authorization","Bearer "+jwt("ADMIN"))).andExpect(status().isOk());
        mvc.perform(get("/api/admin/movies").header("Authorization","Bearer invalid")).andExpect(status().isUnauthorized());
    }
    @Test void fixedPublicWhitelistBlocksFourRequiredRouteFamilies()throws Exception{
        mvc.perform(get("/api/movies")).andExpect(status().isOk());
        for(String path:List.of("/api/cinemas","/api/halls","/api/halls/1/seats","/api/showtimes/1")){
            mvc.perform(get(path)).andExpect(status().isUnauthorized());
            mvc.perform(get(path).header("Authorization","Bearer "+jwt("ADMIN"))).andExpect(status().isForbidden());
        }
    }
    @Test void fixedCorsBlocksOperationAndVersionHeaders()throws Exception{
        mvc.perform(options("/api/admin/showtimes/1").header("Origin","http://localhost:5173").header("Access-Control-Request-Method","PUT").header("Access-Control-Request-Headers","X-Operation-Id,If-Match"))
            .andExpect(status().isForbidden());
    }
    @Test void actualJwtNeverGrantsInternalServiceRightsAndValidOpaqueStillHitsPeerBlocker()throws Exception{
        for(String role:List.of("USER","ADMIN"))mvc.perform(get("/internal/showtimes/1").header("Authorization","Bearer "+jwt(role))).andExpect(status().isUnauthorized()).andExpect(jsonPath("code").value(401));
        mvc.perform(get("/internal/cancellations/pending").header("Authorization","Bearer "+SERVICE)).andExpect(status().isUnauthorized());
    }
    @Test void actualObservabilityOwnsTraceAndPreservesPeerStringErrorFormat()throws Exception{
        assertNotNull(context.getBean(edu.cinema.observability.ObservabilityAutoConfiguration.class));assertNotNull(context.getBean("cinemaTraceFilter"));assertNotNull(context.getBean("cinemaTracePropagation"));
        mvc.perform(get("/api/admin/movies").header("X-Trace-Id","actual-member2-trace")).andExpect(status().isUnauthorized()).andExpect(header().string("X-Trace-Id","actual-member2-trace")).andExpect(jsonPath("traceId").value("actual-member2-trace")).andExpect(jsonPath("code").value("UNAUTHORIZED"));assertNull(MDC.get("traceId"));
    }
}
