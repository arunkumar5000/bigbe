
CREATE TABLE titles_title (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL
);

CREATE TABLE titles_titledetail (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    title_id BIGINT NOT NULL,
    title_image VARCHAR(255) NOT NULL,
    summary VARCHAR(1000) NOT NULL,

    CONSTRAINT fk_title_detail
        FOREIGN KEY (title_id)
        REFERENCES titles_title(id)
        ON DELETE CASCADE
);

alter table titles_titledetail modify column title_image varchar(1000) not null;

CREATE TABLE titles_titlebullet (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    title_id BIGINT NOT NULL,
    text VARCHAR(300) NOT NULL,

    CONSTRAINT fk_bullet_title
        FOREIGN KEY (title_id)
        REFERENCES titles_title(id)
        ON DELETE CASCADE,

    INDEX idx_bullet_title (title_id)
);