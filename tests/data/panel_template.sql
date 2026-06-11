CREATE TABLE `category` (
  `id` int(11) NOT NULL,
  `name` varchar(300) NOT NULL COMMENT 'Category name',
  `position` int(11) NOT NULL,
  `act` int(11) NOT NULL,
  `icon` varchar(300) DEFAULT NULL COMMENT 'Icon html tag',
  `icon_image_id` int(11) DEFAULT NULL,
  `icon_type` tinyint(4) DEFAULT NULL,
  `deleted` tinyint(1) NOT NULL DEFAULT '0',
  `ts_updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Use for cache',
  `hidden_by_ip` tinyint(2) DEFAULT '0' COMMENT 'Hidden for some ip from params',
  `hidden_at` int(11) DEFAULT NULL COMMENT 'Hidden date'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `modules` (
  `id` int(11) NOT NULL,
  `module_id` int(11) NOT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '0'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `orders` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `auto_id` int(11) NOT NULL,
  `page_id` varchar(1000) NOT NULL,
  `charge` decimal(21,7) DEFAULT NULL,
  `cost` decimal(21,7) DEFAULT NULL,
  `charge_currency` varchar(10) NOT NULL,
  `cost_currency` varchar(10) NOT NULL,
  `start_count` int(11) DEFAULT NULL,
  `count` int(11) NOT NULL,
  `overquantity` int(11) NOT NULL,
  `service` int(11) NOT NULL,
  `service_type` tinyint(3) UNSIGNED NOT NULL COMMENT 'default=0, seo=1, comments=2, mentions_with_hashtags=3, mentions_custom_list=4, mentions_hashtag=6, mentions_user_followers=7, mentions_media_likes=8, mentions=9, package=10, drip_feed=12, writing=11, userpass=13, custom_comments_package=14, comment_likes=15, seo_package=16, poll=17, comment_replies=18, seo2=19, invites_from_groups=20, subscription=100,\nsubscription_reselling=101',
  `refill` tinyint(4) NOT NULL DEFAULT '0' COMMENT 'disabled=-1, off=0, processing=1',
  `cancel` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT 'off=0, processing=1',
  `result` int(11) DEFAULT NULL,
  `status` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT 'pending=0, in_progress=1, completed=2, partial=3, canceled=4, processing=5, fail=6, error=7, awaiting=8, special=100',
  `date` int(10) UNSIGNED NOT NULL COMMENT 'Created date, timestamp',
  `date_update` int(10) UNSIGNED NOT NULL COMMENT 'Updated date, timestamp',
  `oid` varchar(1000) NOT NULL,
  `reid` varchar(1000) NOT NULL,
  `api` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT 'default=0, api=1, mass=2, auto=3, refiller=4, dripfeed=5',
  `api_type` int(11) NOT NULL,
  `mode` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT 'manual=0, auto=1',
  `processor` tinyint(4) NOT NULL DEFAULT '-1',
  `balance` decimal(21,7) NOT NULL,
  `rate` decimal(21,4) NOT NULL,
  `send` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT 'pending=0, awaiting=1, send=2',
  `getstatus` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT 'pending=0, awaiting=1, added=2',
  `link` varchar(1000) DEFAULT NULL,
  `parsing_start_count` int(11) DEFAULT NULL,
  `has_profits` tinyint(3) UNSIGNED DEFAULT NULL COMMENT 'no=1, yes=1',
  `remains` int(11) DEFAULT NULL,
  `parent_panel_id` int(11) DEFAULT NULL,
  `task_id` int(11) DEFAULT NULL COMMENT 'Refill task ID',
  `parent_order_id` int(11) DEFAULT NULL,
  `provider_service_id` varchar(1000) DEFAULT NULL,
  `provider_order_id` varchar(1000) DEFAULT NULL,
  `refill_type` tinyint(3) UNSIGNED DEFAULT NULL,
  `social_id` varchar(1000) DEFAULT NULL,
  `last_refill_at` int(10) UNSIGNED DEFAULT NULL COMMENT 'When last refill completed, timestamp',
  `cost_in_panel_currency` decimal(21,7) DEFAULT NULL,
  `profits` decimal(21,7) DEFAULT NULL,
  `variable_1` decimal(21,7) DEFAULT NULL,
  `variable_2` decimal(21,7) DEFAULT NULL,
  `variable_3` decimal(21,7) DEFAULT NULL,
  `variable_4` decimal(21,7) DEFAULT NULL,
  `variable_5` decimal(21,7) DEFAULT NULL,
  `auto_complete` tinyint(3) UNSIGNED DEFAULT '0' COMMENT 'no=0, yes=1, error=2, zero_balance=3, api_error=4, awaiting=5',
  `current_count` int(11) DEFAULT NULL,
  `completion_time` int(10) UNSIGNED DEFAULT NULL COMMENT 'Lead order time, seconds',
  `start_completion_time` int(10) UNSIGNED DEFAULT NULL COMMENT 'Lead service time, seconds',
  `ip` varchar(1000) DEFAULT NULL,
  `variable_11` varchar(1000) DEFAULT NULL,
  `variable_12` varchar(1000) DEFAULT NULL,
  `variable_13` varchar(1000) DEFAULT NULL,
  `variable_14` decimal(21,7) DEFAULT NULL,
  `adminapi_updated_at` int(11) DEFAULT NULL,
  `start_count_error` int(11) DEFAULT NULL COMMENT '1 - parse_error, 2 - 404, 3 - private, 4 - link_is_invalid, 5 - proxy',
  `likes_spread` int(11) DEFAULT NULL,
  `exchange_rate_id` int(11) DEFAULT NULL COMMENT 'Exchange rate id',
  `ip_int` int(11) DEFAULT NULL COMMENT 'REMOTE_ADDR IP address',
  `variable_25` int(11) DEFAULT NULL,
  `variable_26` int(11) DEFAULT NULL,
  `variable_27` int(11) DEFAULT NULL,
  `variable_28` int(11) DEFAULT NULL,
  `variable_29` int(11) DEFAULT NULL,
  `auto_mode` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT 'off=0, dripfeed_or_subscription=1'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `order_details` (
  `order_id` int(11) NOT NULL,
  `params` mediumtext NOT NULL,
  `send_error` text NOT NULL,
  `status_error` text NOT NULL,
  `http_code` varchar(3) NOT NULL,
  `ip` varchar(39) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `services` (
  `id` int(11) NOT NULL,
  `reid` varchar(300) DEFAULT NULL COMMENT 'reid => provider_service_id',
  `reid_backup` varchar(300) CHARACTER SET utf8 DEFAULT NULL COMMENT 'reid backup',
  `params` varchar(1000) DEFAULT NULL COMMENT 'JSON Params',
  `type` int(11) DEFAULT '0' COMMENT '0 - Default 1 - SEO 2 - Comments 3 - Mentions',
  `res` int(11) DEFAULT NULL,
  `mode` tinyint(4) NOT NULL DEFAULT '0',
  `refill` tinyint(1) NOT NULL DEFAULT '0',
  `cancel` tinyint(1) NOT NULL DEFAULT '0',
  `drip_feed` tinyint(1) NOT NULL DEFAULT '0',
  `name` varchar(1000) DEFAULT NULL COMMENT 'Name',
  `desc` varchar(3000) DEFAULT NULL COMMENT 'Description',
  `price` decimal(21,4) NOT NULL DEFAULT '0.0000',
  `overflow` int(11) NOT NULL DEFAULT '0',
  `increment` int(11) NOT NULL DEFAULT '0',
  `minprice` decimal(10,2) NOT NULL DEFAULT '0.00',
  `date` int(11) NOT NULL DEFAULT '0',
  `ts_updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Use for cache',
  `act` int(11) NOT NULL DEFAULT '0' COMMENT '0 - member hide 1 - visible all 3 - admin and member hide',
  `units` varchar(300) DEFAULT NULL COMMENT 'Updated at time',
  `min` int(11) NOT NULL DEFAULT '0',
  `max` int(11) NOT NULL DEFAULT '0',
  `position` int(11) NOT NULL DEFAULT '0',
  `cid` int(11) DEFAULT NULL,
  `validation` int(11) DEFAULT NULL,
  `start_count` int(11) NOT NULL DEFAULT '0',
  `start_type` int(11) NOT NULL DEFAULT '0',
  `link_type` int(11) NOT NULL DEFAULT '0',
  `drip_feed_orders` tinyint(1) NOT NULL DEFAULT '0',
  `provider_id` int(11) UNSIGNED DEFAULT NULL COMMENT 'res => provider_id ',
  `provider_service_id` varchar(1000) DEFAULT NULL COMMENT 'reid => provider_service_id',
  `provider_service_params` text,
  `provider_rate` decimal(21,7) DEFAULT NULL,
  `provider_rate_converted` decimal(20,5) UNSIGNED DEFAULT NULL,
  `provider_min` int(11) DEFAULT NULL,
  `provider_max` int(11) DEFAULT NULL,
  `provider_increment` int(4) DEFAULT NULL COMMENT 'Provider increment value',
  `auto_min` tinyint(1) UNSIGNED DEFAULT '0' COMMENT 'Auto min on/off',
  `auto_max` tinyint(1) UNSIGNED DEFAULT '0' COMMENT 'Auto max on/off',
  `auto_rate` tinyint(1) UNSIGNED DEFAULT '0' COMMENT '1-включено автоматическое обновление цены от услуги провайдера',
  `sync_status` tinyint(4) NOT NULL DEFAULT '0' COMMENT 'For external services, 0 - no sync, 1 - success, 2 - error',
  `auto_status` tinyint(1) UNSIGNED DEFAULT '0' COMMENT '1-включено автоматическое обновление статуса услуги провайдера',
  `auto_cancel` tinyint(1) UNSIGNED DEFAULT '0' COMMENT 'Auto cancel on/off',
  `auto_refill` tinyint(1) UNSIGNED DEFAULT '0' COMMENT 'Auto refill on/off',
  `auto_increment` tinyint(1) DEFAULT '0' COMMENT '1-включено автоматическое обновление auto_increment от услуги провайдера',
  `auto_rate_fixed` decimal(21,4) UNSIGNED DEFAULT NULL COMMENT 'абсолютная составляющая, добавляемая к цене услуги провайдера',
  `auto_rate_percent` smallint(3) UNSIGNED DEFAULT NULL COMMENT '% составляющая, добавляемая к цене услуги провайдера',
  `provider_notify` tinyint(1) UNSIGNED NOT NULL DEFAULT '0' COMMENT '1 – provider turned off the service ',
  `deleted` tinyint(1) NOT NULL DEFAULT '0',
  `refiller` tinyint(1) UNSIGNED NOT NULL DEFAULT '0' COMMENT '1 - On, 0 - Off',
  `refiller_expiry_day` smallint(2) UNSIGNED DEFAULT NULL COMMENT 'Days count to expiry',
  `refiller_provider_id` int(11) UNSIGNED DEFAULT NULL COMMENT 'provider_id from additional_services',
  `refiller_provider_service_id` varchar(1000) DEFAULT '' COMMENT 'Provider service ID',
  `refiller_provider_service_params` varchar(1000) DEFAULT NULL COMMENT 'Refill custom fields values',
  `refiller_minimal_quantity` int(11) DEFAULT NULL,
  `refill_maximum_quantity_percent` int(11) DEFAULT NULL,
  `refiller_type` tinyint(4) DEFAULT '0',
  `fake_subscription` tinyint(1) DEFAULT NULL COMMENT 'Is subscription fake',
  `deny_duplicates` tinyint(1) UNSIGNED NOT NULL DEFAULT '0' COMMENT '1 - Deny, 0 - Allow',
  `auto_complete` tinyint(1) NOT NULL DEFAULT '0' COMMENT '1 - On, 0 - Off',
  `auto_complete_ignore_provider` tinyint(4) NOT NULL DEFAULT '0' COMMENT '0 - not ignore, 1- ignore provider status',
  `average_time` int(11) DEFAULT NULL,
  `average_time_update` tinyint(1) DEFAULT NULL COMMENT '0 - Inactive, 1 - Active',
  `last_update_services_rate_at` int(11) DEFAULT NULL COMMENT 'Last time of update service rate with auto_rate = on',
  `refill_type` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - OFF, 1 - By Provider, 2 - Paid order (Refiller), 3 - Manual',
  `refill_check` tinyint(1) DEFAULT '0' COMMENT '0 - OFF, 1 - On',
  `refill_deny_after_rejection` int(11) NOT NULL DEFAULT '0' COMMENT 'Deny refill button after rejection task, 1 - Enable 0 - Disable',
  `refill_minimal_quantity` int(11) DEFAULT NULL,
  `refill_days` int(11) DEFAULT NULL,
  `refill_count` int(11) DEFAULT NULL,
  `refill_provider_id` int(11) DEFAULT NULL,
  `refill_provider_service_id` varchar(1000) DEFAULT NULL COMMENT 'Refill provider service ID',
  `refill_provider_service_params` varchar(1000) DEFAULT NULL COMMENT 'JSON Refill provider service params',
  `params_backup` varchar(1000) CHARACTER SET utf8 DEFAULT NULL COMMENT 'params backup',
  `refiller_provider_service_params_backup` varchar(1000) CHARACTER SET utf8 DEFAULT NULL COMMENT 'refiller_provider_service_params backup',
  `refill_provider_service_id_backup` varchar(1000) CHARACTER SET utf8 DEFAULT NULL COMMENT 'refill_provider_service_id backup',
  `refill_provider_service_params_backup` varchar(1000) CHARACTER SET utf8 DEFAULT NULL COMMENT 'refill_provider_service_params backup',
  `hidden_by_ip` tinyint(2) DEFAULT '0' COMMENT 'Hidden for some ip from params',
  `hidden_at` int(11) DEFAULT NULL COMMENT 'Hidden date',
  `hidden_for_users` TINYINT NULL DEFAULT 0 COMMENT 'Flag if service is hidden'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `services_updates` (
  `id` int(11) NOT NULL,
  `service_id` int(11) NOT NULL COMMENT 'reference service ID',
  `admin_id` int(11) DEFAULT NULL COMMENT 'reference admin ID',
  `type` tinyint(2) NOT NULL COMMENT '1-New service, 2-Rate decreased, 3-Rate increased, 4-Service enabled, 5-Service disabled',
  `previous` text COMMENT 'before changes values',
  `current` text COMMENT 'current values',
  `is_active` tinyint(1) UNSIGNED NOT NULL DEFAULT '1' COMMENT '1-active, 0-deleted',
  `created_at` int(11) DEFAULT NULL COMMENT 'created timestamp'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `sync_log` (
  `id` int(11) NOT NULL,
  `service_id` int(11) NOT NULL,
  `sync_id` int(11) DEFAULT NULL COMMENT 'link to panels.panel_service_sync_log',
  `old_min` int(11) DEFAULT NULL,
  `old_max` int(11) DEFAULT NULL,
  `old_increment` int(11) DEFAULT NULL COMMENT 'Old service increment value',
  `old_rate` decimal(21,4) DEFAULT NULL,
  `old_status` int(11) DEFAULT NULL,
  `provider_currency` char(3) NOT NULL,
  `provider_min` int(11) DEFAULT NULL,
  `provider_max` int(11) DEFAULT NULL,
  `provider_increment` int(11) DEFAULT NULL COMMENT 'Provider service increment value',
  `provider_rate` decimal(21,7) DEFAULT NULL,
  `provider_status` int(11) DEFAULT NULL,
  `provider_type` int(11) NOT NULL COMMENT '0 - external 1 - perfect',
  `provider_rate_converted` decimal(21,4) DEFAULT NULL,
  `new_rate` decimal(21,4) DEFAULT NULL,
  `old_cancel` int(11) DEFAULT NULL,
  `old_refill_days` int(11) DEFAULT NULL,
  `reason` tinyint(4) DEFAULT NULL COMMENT '1 - from modal\n2 - save service\n3 - cron auto sync',
  `created_at` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

CREATE TABLE `tasks` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `order_id` int(11) NOT NULL DEFAULT '0',
  `provider_id` int(11) NOT NULL,
  `service_id` int(11) DEFAULT NULL,
  `link` varchar(1000) NOT NULL,
  `current_count` int(11) DEFAULT NULL,
  `start_count` int(11) DEFAULT NULL,
  `api` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - by user; 1 - by api',
  `status` tinyint(4) NOT NULL DEFAULT '0',
  `task` tinyint(4) NOT NULL DEFAULT '0',
  `mode` tinyint(1) NOT NULL,
  `internal_provider` tinyint(4) DEFAULT NULL,
  `paid` tinyint(4) DEFAULT NULL,
  `default_mode` tinyint(4) DEFAULT NULL,
  `provider_db` varchar(300) NOT NULL DEFAULT '' COMMENT 'Provider`s panel database name',
  `child_panel_id` int(11) DEFAULT NULL,
  `provider_task` int(11) NOT NULL DEFAULT '0',
  `created_at` int(11) NOT NULL DEFAULT '0',
  `updated_at` int(11) NOT NULL DEFAULT '0',
  `response` text COMMENT 'Response body',
  `res` int(11) NOT NULL DEFAULT '0',
  `reject_reason` varchar(1000) DEFAULT NULL COMMENT 'Reason why the task was not completed'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=COMPACT;

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `login` varchar(32) NOT NULL,
  `email` varchar(300) NOT NULL,
  `referrer_id` int(11) DEFAULT NULL,
  `key` varchar(128) NOT NULL,
  `hash_method` tinyint(1) NOT NULL DEFAULT '0',
  `password_salt` char(32) DEFAULT NULL,
  `hash` varchar(64) NOT NULL,
  `hash_expiry_at` int(11) UNSIGNED DEFAULT NULL,
  `auth_key` varchar(64) NOT NULL,
  `balance` decimal(21,7) NOT NULL,
  `spent` decimal(21,7) NOT NULL,
  `date` int(11) NOT NULL,
  `lastlogin` int(11) NOT NULL,
  `lastip` varchar(200) NOT NULL,
  `apikey_hash` char(64) DEFAULT NULL,
  `apikey_alert` tinyint(1) UNSIGNED DEFAULT '0',
  `is_generated_apikey` tinyint(4) NOT NULL DEFAULT '0',
  `apikey_generate_attempt` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT 'How many attempts to generate API Key were before time delay passed',
  `ref_key` varchar(10) NOT NULL,
  `status` int(11) NOT NULL COMMENT '0 - active; 1 - suspended; 2 - unconfirmed',
  `terms` int(11) NOT NULL,
  `timezone` int(11) NOT NULL DEFAULT '-99',
  `lang` varchar(10) NOT NULL DEFAULT '',
  `options` text NOT NULL,
  `currency` char(3) DEFAULT NULL,
  `services` text,
  `subscription` int(11) NOT NULL,
  `drip_feed` tinyint(1) NOT NULL DEFAULT '0',
  `ticket` int(11) NOT NULL,
  `custom_rates` int(10) UNSIGNED DEFAULT '0',
  `new_payment_status` text,
  `referral_status` tinyint(3) UNSIGNED DEFAULT '1',
  `orders_check_counter` int(11) UNSIGNED NOT NULL DEFAULT '0',
  `block_before` int(11) UNSIGNED NOT NULL DEFAULT '0' COMMENT 'Timestamp',
  `confirmed` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - not confirmed; 1 - confirmed',
  `confirm_email` tinyint(1) UNSIGNED NOT NULL DEFAULT '0',
  `two_fa` tinyint(4) NOT NULL DEFAULT '0' COMMENT 'two factor auth settings flag',
  `two_fa_generated_at` int(11) DEFAULT NULL,
  `two_fa_generate_blocked` tinyint(4) DEFAULT '0',
  `can_change_email` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - no; 1 - yes',
  `resend_email_at` int(11) DEFAULT NULL,
  `change_email_at` int(11) DEFAULT NULL COMMENT 'Self email change on account',
  `has_refill_task` tinyint(1) DEFAULT '0',
  `cpf` varchar(20) DEFAULT NULL,
  `orders_count` int(11) DEFAULT '0' COMMENT 'User orders count',
  `discount` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT '%, min - 0, max - 100',
  `apikey_updated_at` int(11) DEFAULT NULL COMMENT 'Last generated API key timestamp',
  `apikey_used_at` int(11) DEFAULT NULL COMMENT 'Last used API key timestamp',
  `apikey_used_ip` varchar(200) DEFAULT NULL COMMENT 'Last used API key client IP address',
  `new_apikey` tinyint(4) NOT NULL DEFAULT '0' COMMENT '1 - generated new api key, 0 - old apikey',
  `apikey_hash_backup` varchar(64) DEFAULT NULL,
  `malicious_reason` varchar(255) DEFAULT NULL COMMENT 'Reason why user was marked as malicious',
  `allow_hidden_services` TINYINT NULL DEFAULT 0 COMMENT 'Flag to allow user see hidden services'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `users_user_levels` (
  `user_id` int(11) NOT NULL COMMENT 'User ID',
  `user_level_id` int(11) NOT NULL COMMENT 'ID of level from user_levels table'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `user_details` (
  `id` int(11) UNSIGNED NOT NULL,
  `user_id` int(11) NOT NULL,
  `name` varchar(64) NOT NULL COMMENT 'signup_field code',
  `data` varchar(300) NOT NULL,
  `created_at` int(11) NOT NULL,
  `updated_at` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `user_levels` (
  `id` int(11) NOT NULL COMMENT 'ID',
  `discount` tinyint(3) NOT NULL COMMENT '% of discount for users',
  `total_spent` int(11) NOT NULL COMMENT 'Amount spent to achieve level',
  `is_default` tinyint(1) NOT NULL COMMENT 'Is default for new users',
  `created_at` int(11) NOT NULL COMMENT 'Created at',
  `updated_at` int(11) NOT NULL COMMENT 'Updated at'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `user_prices` (
  `id` int(11) NOT NULL,
  `uid` int(11) NOT NULL,
  `sid` int(11) NOT NULL,
  `price` decimal(21,4) DEFAULT NULL,
  `percent` tinyint(1) DEFAULT '0' COMMENT '0 - value; 1 - percent'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

ALTER TABLE `category`
  ADD PRIMARY KEY (`id`),
  ADD KEY `act` (`act`),
  ADD KEY `idx_hidden_by_ip` (`hidden_by_ip`);

ALTER TABLE `modules`
  ADD PRIMARY KEY (`id`);

ALTER TABLE `orders`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_oid` (`oid`(768)),
  ADD KEY `idx_user_id` (`user_id`),
  ADD KEY `idx_auto_id` (`auto_id`),
  ADD KEY `idx_status` (`status`),
  ADD KEY `idx_mode` (`mode`),
  ADD KEY `idx_service` (`service`),
  ADD KEY `idx_api_type` (`api_type`),
  ADD KEY `idx_api` (`api`),
  ADD KEY `idx_date` (`date`),
  ADD KEY `idx_mode_service_status` (`mode`,`service`,`status`),
  ADD KEY `idx_user_id_auto_id_status` (`user_id`,`auto_id`,`status`),
  ADD KEY `page_id` (`page_id`(768)),
  ADD KEY `idx_has_profits` (`has_profits`),
  ADD KEY `profits` (`profits`),
  ADD KEY `idx_date__auto_id` (`date`,`auto_id`),
  ADD KEY `idx_date__status` (`date`,`status`),
  ADD KEY `idx_date__mode` (`date`,`mode`),
  ADD KEY `idx_date__service` (`date`,`service`),
  ADD KEY `idx_date__api` (`date`,`api`),
  ADD KEY `idx_auto_mode` (`auto_mode`) USING BTREE,
  ADD KEY `idx_date__auto_mode` (`date`,`auto_mode`) USING BTREE,
  ADD KEY `idx_date__auto_mode__status__mode__service__api` (`date`,`auto_mode`,`status`,`mode`,`service`,`api`) USING BTREE;

ALTER TABLE `order_details`
  ADD PRIMARY KEY (`order_id`);

ALTER TABLE `services`
  ADD PRIMARY KEY (`id`),
  ADD KEY `cid` (`cid`),
  ADD KEY `idx_hidden_by_ip` (`hidden_by_ip`);

ALTER TABLE `services_updates`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_admin_id` (`admin_id`) USING BTREE,
  ADD KEY `idx_type` (`type`) USING BTREE,
  ADD KEY `idx_service_id` (`service_id`) USING BTREE;

ALTER TABLE `tasks`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_status_task` (`status`,`task`) USING BTREE,
  ADD KEY `idx_status_mode` (`status`,`mode`) USING BTREE,
  ADD KEY `idx_status` (`status`) USING BTREE,
  ADD KEY `idx_mode` (`mode`) USING BTREE,
  ADD KEY `idx_task` (`task`) USING BTREE,
  ADD KEY `idx_order_id_user_id` (`order_id`,`user_id`) USING BTREE,
  ADD KEY `fk_tasks__services` (`service_id`),
  ADD KEY `idx_tasks_user_id_task` (`user_id`,`task`);

ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `unique_apikey_hash` (`apikey_hash`),
  ADD KEY `status` (`status`),
  ADD KEY `login` (`login`),
  ADD KEY `idx_apikey_hash_status` (`apikey_hash`,`status`),
  ADD KEY `idx_users_referrer_id` (`referrer_id`);

ALTER TABLE `users_user_levels`
  ADD PRIMARY KEY (`user_id`);

ALTER TABLE `user_details`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uniq_user_id_name` (`user_id`,`name`);

ALTER TABLE `user_levels`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `index_unique_total_spent` (`total_spent`);

ALTER TABLE `user_prices`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `unique_uid_sid` (`uid`,`sid`) USING BTREE,
  ADD KEY `idx_uid` (`uid`) USING BTREE,
  ADD KEY `idx_sid` (`sid`) USING BTREE,
  ADD KEY `idx_uid_sid` (`uid`,`sid`) USING BTREE;

ALTER TABLE `category`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `modules`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `orders`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `services`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `services_updates`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `sync_log`
  ADD PRIMARY KEY (`id`);

ALTER TABLE `sync_log`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `tasks`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `user_details`
  MODIFY `id` int(11) UNSIGNED NOT NULL AUTO_INCREMENT;

ALTER TABLE `user_levels`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT COMMENT 'ID', AUTO_INCREMENT=2;

ALTER TABLE `user_prices`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `services_updates`
  ADD CONSTRAINT `fk__service_id__services.id` FOREIGN KEY (`service_id`) REFERENCES `services` (`id`);

ALTER TABLE `user_details`
  ADD CONSTRAINT `fk_user_details_user_id_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;
