install.packages("nflfastR")
install.packages("tidyverse")


library(nflfastR)
library(tidyverse)

seasons <- 2020:2025

pbp <- load_pbp(seasons)

pbp_clean <- pbp %>%
  filter(play_type %in% c("pass", "run")) %>%
  filter(!is.na(epa))

#QB Stats
qb_stats <- pbp_clean %>%
  filter(!is.na(passer_player_name)) %>%
  group_by(player = passer_player_name, season) %>%
  summarise(
    plays = n(),
    epa_per_play = mean(epa, na.rm = TRUE),
    yards = sum(passing_yards, na.rm = TRUE),
    tds = sum(pass_touchdown, na.rm = TRUE),
    ints = sum(interception, na.rm = TRUE)
  )

#RB Stats
rb_stats <- pbp_clean %>%
  filter(!is.na(rusher_player_name)) %>%
  group_by(player = rusher_player_name, season) %>%
  summarise(
    carries = n(),
    epa_per_play = mean(epa, na.rm = TRUE),
    yards = sum(rushing_yards, na.rm = TRUE),
    tds = sum(rush_touchdown, na.rm = TRUE)
  )

#REC (WR/TE) Stats
rec_stats <- pbp_clean %>%
  filter(!is.na(receiver_player_name)) %>%
  group_by(player = receiver_player_name, season) %>%
  summarise(
    targets = n(),
    epa_per_play = mean(epa, na.rm = TRUE),
    yards = sum(receiving_yards, na.rm = TRUE),
    tds = sum(pass_touchdown, na.rm = TRUE)
  )

#clean
qb_stats <- qb_stats %>% filter(plays > 100)
rb_stats <- rb_stats %>% filter(carries > 50)
rec_stats <- rec_stats %>% filter(targets > 50)

#combine
qb_stats <- qb_stats %>% mutate(position = "QB")
rb_stats <- rb_stats %>% mutate(position = "RB")
rec_stats <- rec_stats %>% mutate(position = "WR/TE")

players <- bind_rows(qb_stats, rb_stats, rec_stats)

#export
write.csv(players, "players.csv", row.names = FALSE)
