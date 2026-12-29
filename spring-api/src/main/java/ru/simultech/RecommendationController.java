package ru.simultech;

import java.util.List;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class RecommendationController {
    private final JdbcTemplate jdbc;

    public RecommendationController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public record Skill(long id, String name, int importance, List<String> trainingMethods) {}
    public record Recommendation(String profession, List<Skill> skills) {}

    @GetMapping("/api/soft-skills/recommend")
    public Recommendation recommend(@RequestParam(defaultValue = "product_manager") String profession) {
        List<Skill> skills = jdbc.query("""
            SELECT s.id, s.name, p.importance
            FROM SIMULTECH.soft_skills s
            JOIN SIMULTECH.profession_soft_skills p ON p.soft_skill_id = s.id
            WHERE p.profession = ?
            ORDER BY p.importance DESC, s.id
            LIMIT 5
            """, (row, index) -> new Skill(
                row.getLong("id"),
                row.getString("name"),
                row.getInt("importance"),
                jdbc.queryForList("""
                    SELECT description FROM SIMULTECH.training_methods
                    WHERE soft_skill_id = ? ORDER BY id
                    """, String.class, row.getLong("id"))
            ), profession);
        return new Recommendation(profession, skills);
    }
}
