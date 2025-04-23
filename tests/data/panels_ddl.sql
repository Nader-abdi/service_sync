CREATE TABLE `additional_services` (
  `provider_id` int(11) NOT NULL COMMENT 'Provider id',
  `id` int(11) DEFAULT NULL COMMENT 'DEPRECATED, not use',
  `name` varchar(300) COLLATE utf8mb4_general_ci NOT NULL,
  `panel_id` int(11) DEFAULT NULL,
  `custom_panel_id` int(11) DEFAULT NULL COMMENT 'Field for backup',
  `domain` varchar(300) DEFAULT NULL,
  `res` int(11) NOT NULL,
  `apihelp` varchar(2000) NOT NULL,
  `content` longtext NOT NULL,
  `name_script` varchar(1000) NOT NULL,
  `currency` varchar(10) NOT NULL,
  `type` int(11) NOT NULL COMMENT 'Тип процессора 0 - не gyp, 1 - gyp',
  `store` tinyint(1) NOT NULL DEFAULT '0',
  `status` int(11) NOT NULL COMMENT 'Статус работы 0 - работает 1 - не работает, 2 - не доделан',
  `custom_status` int(11) DEFAULT NULL COMMENT 'Field for backup',
  `search` int(11) NOT NULL,
  `username` varchar(300) NOT NULL,
  `password` varchar(300) NOT NULL,
  `skype` varchar(300) NOT NULL,
  `type_name` varchar(300) NOT NULL,
  `sc` int(11) NOT NULL,
  `start_count` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'renamed sc -> start_count',
  `callback` tinyint(1) NOT NULL,
  `refill` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - нет, 1 - основной параметр, 2 - дополнительный параметр',
  `cancel` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - нет, 1 - основной параметр, 2 - дополнительный параметр',
  `auto_services` int(11) NOT NULL COMMENT '0 - not auto list, 1 - auto list, 2 - custom string',
  `auto_order` int(11) NOT NULL DEFAULT '1',
  `processing` int(11) NOT NULL DEFAULT '1',
  `show_id` int(11) NOT NULL DEFAULT '1',
  `input_type` int(11) NOT NULL,
  `provider_authkeys_field` int(11) NOT NULL COMMENT 'Дублирует поле input_type. Определяет ключем набор полей редактирования провайдера из файлового конфига',
  `proxy` varchar(1000) NOT NULL,
  `string_type` int(11) NOT NULL,
  `string_name` int(11) NOT NULL COMMENT '0 - String, 1 - Service, 2 - type, 3 - serviceID, 4 - id, 5 - service, 6 - product_id, 7 - service_id, 8 - string, 9 - category, 10 - ordertype, 11 - package_id, 12 - methodname, 13 - , 14 - orderType, 15 - services, 16 - serviceid, 17 - id_service, 18 - SERVICEID, 19 - o_type, 20 - act, 21 - order_service, 22 - product, 23 - tid, 24 - order_service, 25 - action, 26 - time_need_viewer, 27 - order_type, 28 - service_code, 29 - name, 30 - service_code, 31 - ProductId, 32 - sayfa, 33 - Hizmet, 34 - paket_id, 35 - minute',
  `params` longtext NOT NULL,
  `services_params` mediumtext,
  `services_request_count` int(11) DEFAULT NULL COMMENT 'NULL - default 2 (set on python). Max count simultaneous requests for services',
  `services_check_interval` int(11) DEFAULT NULL COMMENT 'NULL - default 60 seconds (set on python). Min pause in seconds between requests (for each panel independently)',
  `api_processing_url` varchar(300) DEFAULT NULL,
  `sender_params` mediumtext,
  `getstatus_params` mediumtext,
  `getstatus_mass_params` mediumtext,
  `balance_params` mediumtext,
  `type_services` mediumtext NOT NULL,
  `date` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `default_order_status` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'статус заказа после успешной отправки заказа',
  `manual_order_status` tinyint(1) NOT NULL DEFAULT '0',
  `sender_request_count` tinyint(3) UNSIGNED NOT NULL DEFAULT '1' COMMENT 'max value = 100',
  `send_method` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - perfectpanel, 1 - default sender, 2 - multicurl sender, 3 - multiaddorder',
  `service_auto_min` tinyint(1) NOT NULL,
  `service_auto_max` tinyint(1) NOT NULL,
  `provider_rate` tinyint(1) NOT NULL,
  `service_view` int(11) NOT NULL COMMENT '0:простой провайдер, 1:PP, 2:сложный провайдер, 10:403, 11:76, 12:416, 13:265, 14:1649',
  `service_options` mediumtext COMMENT '[], key — id услуги провайдера, value – параметры услуги (refill, cancel, shown_fields). Для service_view=[0,2]',
  `provider_service_id_label` smallint(6) DEFAULT '0' COMMENT '0 - String, 1 - Service, 2 - type, 3 - serviceID, 4 - id, 5 - service, 6 - product_id, 7 - service_id, 8 - string, 9 - category, 10 - ordertype, 11 - package_id, 12 - methodname, 13 - , 14 - orderType, 15 - services, 16 - serviceid, 17 - id_service, 18 - SERVICEID, 19 - o_type, 20 - act, 21 - order_service, 22 - product, 23 - tid, 24 - order_service, 25 - action, 26 - time_need_viewer, 27 - order_type, 28 - service_code, 29 - name, 30 - service_code, 31 - ProductId, 32 - sayfa, 33 - Hizmet, 34 - paket_id, 35 - minute, 36 - path, 37 - serviceCode, 38 - network',
  `default_service_type` tinyint(3) UNSIGNED DEFAULT '0' COMMENT 'Дефолтный тип для провайдеров с provider_service_id_label = 13',
  `provider_service_settings` text CHARACTER SET utf8 COMMENT 'provider services setting json config',
  `provider_service_settings_old` text,
  `provider_service_api_error` mediumtext COMMENT 'json массив признака ошибок в ответе от API провайдера',
  `import` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT '1-провайдер поддержтивает импорт услуг, 0-не поддерживает',
  `service_description` tinyint(3) UNSIGNED DEFAULT '1' COMMENT '1-поддерживает description сервисов, 0-не поддерживает',
  `service_auto_update_rate` tinyint(3) UNSIGNED DEFAULT '0' COMMENT '1-поддерживает ли провайдер автоматическое обновление services.provider_rate',
  `service_auto_rate` tinyint(3) UNSIGNED DEFAULT '0' COMMENT '1-поддерживает ли провайдер автоматическое обновление services.price',
  `service_auto_status` tinyint(1) DEFAULT '0' COMMENT '1-поддерживает автоматические обновление статуса',
  `service_auto_increment` tinyint(1) DEFAULT '0' COMMENT '1-поддерживает ли автоматический increment',
  `service_count` int(11) DEFAULT '0',
  `service_inuse_count` int(11) DEFAULT '0',
  `subscriptions` tinyint(1) DEFAULT NULL COMMENT 'Is subscriptions supported',
  `show_provider_service_id` tinyint(1) NOT NULL DEFAULT '0' COMMENT '1-показываем provider_service_id в сервисах',
  `checker_name_script` varchar(1000) DEFAULT NULL,
  `checker_success` longtext COMMENT 'tmp column, for checker',
  `checker_success_md5` varchar(32) DEFAULT NULL COMMENT 'tmp column, for checker',
  `checker_error` varchar(1000) DEFAULT NULL,
  `checked_at` int(11) DEFAULT NULL,
  `can_edit` tinyint(4) DEFAULT '0',
  `cancel_params` longtext,
  `cancel_tasker_priority` tinyint(1) NOT NULL DEFAULT '0',
  `refill_params` longtext,
  `refill_tasker_priority` tinyint(1) NOT NULL DEFAULT '0',
  `getstatus_method` tinyint(1) DEFAULT '0' COMMENT '0 - thread, 1 - thread json, 2 - mass',
  `getstatus_orders_per_request` int(10) UNSIGNED DEFAULT '1',
  `getstatus_request_count` int(10) UNSIGNED DEFAULT '1',
  `getstatus_request_method_json` tinyint(1) DEFAULT '0',
  `getstatus_gzip_deflate` tinyint(1) DEFAULT '0',
  `getstatus_http_20` tinyint(1) DEFAULT '0',
  `getstatus_parse_response_encoding` tinyint(1) DEFAULT '1' COMMENT '1 - utf-8, 0 - latin-1',
  `notes` mediumtext,
  `hash_id` varchar(32) DEFAULT NULL,
  `python_sender_priority` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT '0 - priority JSON, 1 - priority Python',
  `python_getstatus_priority` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT '0 - priority JSON, 1 - priority Python',
  `auto_scanner` tinyint(1) DEFAULT '0' COMMENT '0 - default, 1 - scanner',
  `current_history_record` int(11) DEFAULT NULL COMMENT 'id from super_providers_edit_logs table',
  `tasker_send_method` tinyint(1) DEFAULT 1,
  `tasker_requests_limit` int default 1 COMMENT 'Tasker requests limit'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;


ALTER TABLE `additional_services`
  ADD PRIMARY KEY (`provider_id`),
  ADD UNIQUE KEY `uniq_name` (`name`),
  ADD UNIQUE KEY `uniq_hash_id` (`hash_id`),
  ADD UNIQUE KEY `uniq_panel_id` (`panel_id`),
  ADD KEY `res` (`res`),
  ADD KEY `domain` (`domain`);

CREATE TABLE `exchange_rates` (
  `id` int(11) NOT NULL,
  `source` varchar(255) NOT NULL,
  `source_currency` char(3) NOT NULL,
  `currency` char(3) NOT NULL,
  `rate` decimal(20,5) NOT NULL,
  `created_at` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

ALTER TABLE `exchange_rates`
  ADD PRIMARY KEY (`id`),
  ADD KEY `created_at` (`created_at`),
  ADD KEY `currency` (`currency`);

ALTER TABLE `exchange_rates`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;
COMMIT;

CREATE TABLE `user_services` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `pid` int(11) NOT NULL,
  `panel_id` int(11) NOT NULL COMMENT 'Дублирует поле pid',
  `aid` int(11) NOT NULL,
  `provider_id` int(11) NOT NULL COMMENT 'Дублирует поле aid',
  `provider_user_id` int(11) DEFAULT NULL,
  `passwd_hash` text,
  `apikey_hash` text,
  `apikey_alert` tinyint(1) unsigned DEFAULT '0',
  `login_hash` text,
  `wighlight` tinyint(1) unsigned NOT NULL DEFAULT '0' COMMENT '(0 - disabled, 1 - enabled)',
  `wighlight_color` varchar(6) DEFAULT NULL COMMENT 'HTML color - f2dede',
  `login_hash_backup` varchar(1000) DEFAULT NULL,
  `alias` varchar(300) NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  KEY `aid` (`aid`),
  KEY `pid` (`pid`),
  KEY `pid_2` (`pid`,`aid`),
  KEY `idx_panel_id_provider_id` (`panel_id`,`provider_id`),
  KEY `provider_id` (`provider_id`),
  KEY `panel_id` (`panel_id`)
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8;


CREATE TABLE `project` (
  `id` int NOT NULL,
  `code` char(6) CHARACTER SET utf8mb3 DEFAULT NULL,
  `cid` int NOT NULL,
  `site` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT 'Domain name',
  `name` varchar(1000) CHARACTER SET utf8mb3 NOT NULL,
  `subdomain` int DEFAULT NULL,
  `skype` varchar(1000) CHARACTER SET utf8mb3 NOT NULL,
  `expired` int NOT NULL COMMENT 'Date when the panel expires',
  `date` int NOT NULL COMMENT 'Created at',
  `act` int NOT NULL COMMENT '0 - frozen; 1 - active; 2 - terminated; 3 - pending; 4 - canceled',
  `hide` tinyint(1) DEFAULT '0' COMMENT 'Hide inactive project from user in my',
  `child_panel` tinyint(1) NOT NULL COMMENT 'Flag that shows if the panel is a child of another panel',
  `provider_id` int NOT NULL COMMENT 'Id of the panel as provider',
  `folder` varchar(6) CHARACTER SET utf8mb3 NOT NULL,
  `folder_content` text CHARACTER SET utf8mb3 NOT NULL,
  `panel_theme_id` int(11) NOT NULL DEFAULT 1 COMMENT 'Panel Theme ID',
  `theme_custom` varchar(300) CHARACTER SET utf8mb3 NOT NULL,
  `theme_default` varchar(300) CHARACTER SET utf8mb3 NOT NULL,
  `list_styles` text CHARACTER SET utf8mb3 COMMENT 'Current theme style files',
  `list_scripts` text CHARACTER SET utf8mb3 COMMENT 'Current theme scripts files',
  `ssl` int NOT NULL,
  `theme_path` varchar(500) CHARACTER SET utf8mb3 NOT NULL,
  `assets_updated_at` int NOT NULL DEFAULT '1552562773',
  `rtl` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'Flag for languages that write right to left(e.g. Arabic)',
  `utc` int NOT NULL,
  `db` varchar(300) CHARACTER SET utf8mb3 NOT NULL COMMENT 'A database associated with the panel',
  `db_archived` varchar(300) CHARACTER SET utf8 NOT NULL COMMENT 'Db name in archive',
  `db_name_old` varchar(300) CHARACTER SET utf8mb3 DEFAULT NULL COMMENT 'Old name of database',
  `apikey_hash` char(64) CHARACTER SET utf8mb3 DEFAULT NULL,
  `apikey_v2_hash` char(64) CHARACTER SET utf8mb3 DEFAULT NULL,
  `plan` int NOT NULL COMMENT 'Id of a tariff plan',
  `tariff` int NOT NULL COMMENT 'deprecated use new table project_tariff',
  `last_count` int NOT NULL COMMENT 'Number of orders made from the panels last month',
  `current_count` int NOT NULL COMMENT 'Current number of orders',
  `forecast_count` int NOT NULL COMMENT 'Deprecated use new table project_tariff',
  `paypal` int NOT NULL,
  `type` int NOT NULL,
  `lang` varchar(32) CHARACTER SET utf8mb3 NOT NULL,
  `language_id` int NOT NULL,
  `currency` int NOT NULL,
  `seo` int NOT NULL,
  `comments` int NOT NULL,
  `mentions` int NOT NULL,
  `mentions_wo_hashtag` int NOT NULL,
  `mentions_custom` int NOT NULL,
  `mentions_hashtag` int NOT NULL,
  `mentions_follower` int NOT NULL,
  `mentions_likes` int NOT NULL,
  `seo_package` tinyint(1) NOT NULL,
  `writing` int NOT NULL COMMENT 'Deprecated',
  `drip_feed` tinyint NOT NULL COMMENT '0 - Disabled, 1 - Enabled',
  `userpass` int NOT NULL,
  `validation` int NOT NULL,
  `start_count` int NOT NULL,
  `getstatus` int NOT NULL,
  `custom` int NOT NULL,
  `custom_header` text CHARACTER SET utf8mb3 NOT NULL,
  `custom_footer` text CHARACTER SET utf8mb3 NOT NULL,
  `google_verification_code` varchar(100) CHARACTER SET utf8mb3 DEFAULT NULL,
  `seo_title` varchar(3000) CHARACTER SET utf8mb3 NOT NULL COMMENT 'Panel page title',
  `seo_desc` varchar(3000) CHARACTER SET utf8mb3 NOT NULL COMMENT 'Panel meta description',
  `seo_key` varchar(3000) CHARACTER SET utf8mb3 NOT NULL COMMENT 'Panel keywords',
  `package` int NOT NULL,
  `captcha` int NOT NULL COMMENT '0 - on, 1 - off',
  `logo` varchar(300) CHARACTER SET utf8mb3 NOT NULL,
  `favicon` varchar(300) CHARACTER SET utf8mb3 NOT NULL,
  `public_service_list` int NOT NULL COMMENT 'Deprecated',
  `ticket_system` tinyint(1) NOT NULL COMMENT 'Can work with tickets',
  `registration_page` tinyint(1) NOT NULL,
  `terms_checkbox` tinyint(1) NOT NULL,
  `skype_field` tinyint(1) NOT NULL COMMENT 'Rule for skype field',
  `name_fields` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'Can work with name fields',
  `name_modal` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'Can work with info modal',
  `service_description` int NOT NULL,
  `service_categories` int NOT NULL,
  `last_payment` int NOT NULL,
  `ticket_per_user` int NOT NULL,
  `auto_order` int NOT NULL,
  `currency_format` int NOT NULL COMMENT ' Currency format(separator symbol)',
  `currency_code` char(3) CHARACTER SET utf8mb3 DEFAULT NULL COMMENT 'Code of a currency',
  `tasks` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'Can work with tasks',
  `custom_header_last` text CHARACTER SET utf8mb3 NOT NULL,
  `custom_footer_last` text CHARACTER SET utf8mb3 NOT NULL,
  `hash_method` tinyint NOT NULL DEFAULT '0' COMMENT '(0 - md5, 1 - bcrypt)',
  `hash_salt` varchar(64) CHARACTER SET utf8mb3 DEFAULT NULL,
  `child_panels_selling` tinyint(1) DEFAULT '0' COMMENT 'deprecated, module settings | 1-child panel selling supported, 0 - no',
  `child_panel_price` decimal(20,2) DEFAULT NULL COMMENT 'deprecated, module settings | Child panel price for selling',
  `child_panel_section` tinyint(1) NOT NULL DEFAULT '0' COMMENT '1 - minimum one child panel sold, 0 - no sold child panels',
  `panel_id` int DEFAULT NULL COMMENT 'Panel ID with which the order came',
  `panel_user_id` int DEFAULT NULL COMMENT 'User ID who ordered the panel',
  `notification_email` varchar(300) CHARACTER SET utf8mb3 NOT NULL,
  `forgot_password` tinyint(1) NOT NULL COMMENT '0 - disabled, 1 - enabled',
  `no_invoice` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - disabled, 1 - enabled',
  `js_error_tracking` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - disabled, 1 - enabled',
  `no_referral` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - disabled, 1 - enabled',
  `admin_api_v2` tinyint(1) NOT NULL DEFAULT '0',
  `amazon_ses` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'Amazon ses flag',
  `paypal_fraud_settings` text CHARACTER SET utf8mb3 COMMENT 'Panel PayPal payments fraud system settings ',
  `whois_lookup` text CHARACTER SET utf8mb3 COMMENT 'Json domain data',
  `nameservers` text CHARACTER SET utf8mb3 COMMENT 'Json domain nameservers data',
  `dns_checked_at` int UNSIGNED DEFAULT NULL COMMENT 'Last dns-check timestamp',
  `dns_status` tinyint UNSIGNED DEFAULT NULL COMMENT 'dns-check result: null-неизвестно, 0-не наши ns, 1-наш ns',
  `affiliate_minimum_payout` decimal(20,2) DEFAULT NULL COMMENT 'deprecated, module settings',
  `affiliate_commission_rate` decimal(20,2) DEFAULT NULL COMMENT 'deprecated, module settings',
  `affiliate_approve_payouts` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'deprecated, module settings | 0 - manual, 1 - auto',
  `affiliate_system` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'deprecated, module settings | 0 - off, 1 - active',
  `tickets_assignment` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'deprecated, module settings | 0 - off, 1 - active, 2 - auto assign',
  `average_time_module` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'deprecated, module settings | 0 - off, 1 - on Services page, 2 - on New Order page, 3 - on Services and New Order pages',
  `users` int UNSIGNED DEFAULT NULL COMMENT 'panel users count',
  `languages_for_child_panel` text CHARACTER SET utf8mb3,
  `export_custom_variables` tinyint(1) NOT NULL DEFAULT '0' COMMENT '1 - support export custom variables',
  `new_order_service_name` varchar(1000) CHARACTER SET utf8mb3 DEFAULT NULL,
  `service_auto_rate_format` tinyint(1) DEFAULT '2' COMMENT 'Decimal sign number',
  `notification_manual_orders` int DEFAULT NULL,
  `notification_fail_orders` int DEFAULT NULL,
  `notification_new_ticket_message` int DEFAULT NULL,
  `affiliate_for` tinyint(1) NOT NULL DEFAULT '1' COMMENT '0 - for all users, 1 - for user with balance',
  `payments_history` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - payments from params date, 1 - all payments',
  `free_balance` tinyint UNSIGNED NOT NULL DEFAULT '0' COMMENT 'deprecated, module settings | 1-Free balance enabled, 0-disabled',
  `free_balance_amount` decimal(10,2) UNSIGNED NOT NULL DEFAULT '0.00' COMMENT 'deprecated, module settings',
  `average_time` tinyint UNSIGNED NOT NULL DEFAULT '0' COMMENT '0 - disabled, 1 - enabled',
  `editor_theme_id` int UNSIGNED DEFAULT NULL,
  `editor_style_id` int UNSIGNED DEFAULT NULL,
  `has_drip_feed_orders` tinyint(1) NOT NULL DEFAULT '0',
  `has_subscriptions_orders` tinyint(1) NOT NULL DEFAULT '0',
  `email_confirmation` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - disabled; 1 - enabled',
  `has_cancel_task` tinyint(1) NOT NULL DEFAULT '0',
  `has_refill_task` tinyint(1) NOT NULL DEFAULT '0',
  `visual` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - twig editor, 1 - visual editor',
  `cpf_mode` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - disabled, 1 - enabled',
  `blocked_countries` json DEFAULT NULL COMMENT 'List of countries blocked by the panel',
  `minimum_drip_feed_interval` int UNSIGNED NOT NULL DEFAULT '1',
  `editor_token` char(6) CHARACTER SET utf8mb3 DEFAULT NULL,
  `reports_redis` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - reports as usual, 1 - use redis',
  `predefined_content` tinyint DEFAULT NULL,
  `suspended` tinyint(1) DEFAULT '0' COMMENT '0 - disabled, 1 - enabled',
  `suspend_reason` varchar(3000) CHARACTER SET utf8mb3 DEFAULT NULL,
  `hash_id` varchar(32) CHARACTER SET utf8mb3 DEFAULT NULL,
  `allow_notification_edit` tinyint(1) NOT NULL DEFAULT '0' COMMENT 'allow edit some notification settings',
  `utm` varchar(500) DEFAULT NULL COMMENT 'utm marks'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;


CREATE TABLE `sender_orders` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `panel_id` int(11) NOT NULL,
  `provider_id` int(11) NOT NULL DEFAULT '0',
  `panel_db` varchar(300) NOT NULL,
  `order_id` int(11) NOT NULL,
  `service_id` int(11) NOT NULL DEFAULT '0',
  `order_details_params` mediumtext NOT NULL,
  `send_method` int(11) NOT NULL DEFAULT '0' COMMENT '0 - perfectpanel, 1 - default sender, 2 - multicurl sender, 3 - multiaddorder',
  `refiller` tinyint(4) NOT NULL DEFAULT '0',
  `status` int(11) NOT NULL,
  `stores` tinyint(4) NOT NULL DEFAULT '0',
  `updated_at` int(11) DEFAULT NULL,
  `created_at` timestamp DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `panel_id_4` (`panel_id`,`order_id`),
  KEY `send_method` (`send_method`,`status`)
) ENGINE=InnoDB AUTO_INCREMENT=3994 DEFAULT CHARSET=utf8;


CREATE TABLE `getstatus` (
  `id` bigint(11) NOT NULL AUTO_INCREMENT,
  `date_create` int(11) NOT NULL DEFAULT '0',
  `pid` int(11) NOT NULL DEFAULT '0',
  `oid` int(11) NOT NULL DEFAULT '0',
  `roid` varchar(1000) DEFAULT NULL,
  `passwd_hash` text,
  `apikey_hash` text,
  `login_hash` text,
  `test_passwd_hash` text COMMENT 'For debug mode usage',
  `test_apikey_hash` text COMMENT 'For debug mode usage',
  `test_login_hash` text COMMENT 'For debug mode usage',
  `proxy` varchar(1000) DEFAULT NULL,
  `res` int(11) NOT NULL DEFAULT '0',
  `provider_id` int(11) NOT NULL DEFAULT '0',
  `provider_service_id` varchar(1000) NOT NULL DEFAULT '',
  `provider_service_params` varchar(1000) DEFAULT NULL,
  `reid` varchar(1000) DEFAULT NULL,
  `page_id` varchar(1000) DEFAULT NULL,
  `count` int(11) NOT NULL DEFAULT '0',
  `start_count` int(11) DEFAULT NULL,
  `status` int(11) NOT NULL DEFAULT '0',
  `type` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - panels external, 1 - panels internal, 2 - stores external, 3 - stores internal',
  `updated_at` int(11) DEFAULT NULL,
  `created_at` int(11) DEFAULT NULL,
  `store` tinyint(1) NOT NULL DEFAULT '0',
  `server_id` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `pid` (`pid`,`oid`,`store`),
  KEY `id` (`id`),
  KEY `status` (`status`),
  KEY `pid_2` (`pid`,`oid`),
  KEY `status_4` (`status`,`type`),
  KEY `type` (`type`),
  KEY `type_2` (`type`,`updated_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


ALTER TABLE `project`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uniq_code` (`code`),
  ADD UNIQUE KEY `uniq_hash_id` (`hash_id`),
  ADD UNIQUE KEY `uniq_apikey_hash` (`apikey_hash`),
  ADD UNIQUE KEY `uniq_apikey_v2_hash` (`apikey_v2_hash`),
  ADD KEY `site` (`site`(255)),
  ADD KEY `act` (`act`),
  ADD KEY `idx_cid` (`cid`),
  ADD KEY `idx_act_date_child_panel` (`act`,`date`,`child_panel`),
  ADD KEY `idx_child_panel` (`child_panel`),
  ADD KEY `fk_project__editor_themes` (`editor_theme_id`),
  ADD KEY `fk_project__editor_styles` (`editor_style_id`),
  ADD KEY `idx_project_plan` (`plan`);


ALTER TABLE `project`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;


CREATE TABLE `panel_tasks` (
  `id` int NOT NULL,
  `panel_id` int NOT NULL DEFAULT '0',
  `panel_db` varchar(300) COLLATE utf8mb4_general_ci NOT NULL DEFAULT '',
  `task_id` int NOT NULL DEFAULT '0',
  `task` tinyint(1) NOT NULL,
  `status` tinyint(1) NOT NULL,
  `send_method` tinyint NOT NULL DEFAULT '2' COMMENT '(1 - local, 2 - external)',
  `provider_id` int DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci ROW_FORMAT=DYNAMIC;


ALTER TABLE `panel_tasks`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_panel_id__task_id` (`panel_id`,`task_id`);


ALTER TABLE `panel_tasks`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

CREATE TABLE `panel_notifications_alert` (
  `id` int(10) UNSIGNED NOT NULL,
  `panel_id` int(11) NOT NULL,
  `notification_manual_orders` int(11) DEFAULT NULL,
  `notification_fail_orders` int(11) DEFAULT NULL,
  `notification_new_ticket_message` int(11) DEFAULT NULL,
  `renew` tinyint(1) NOT NULL DEFAULT '0',
  `child_panel_frozen` tinyint(4) NOT NULL DEFAULT '0' COMMENT '0 - notification will not send, 1 - child panel frozen notification will send'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

ALTER TABLE `panel_notifications_alert`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_panel_notifications_alert_project` (`panel_id`);

ALTER TABLE `panel_notifications_alert`
  ADD CONSTRAINT `fk_panel_notifications_alert_project` FOREIGN KEY (`panel_id`) REFERENCES `project` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

CREATE TABLE `auto_orders_start_count` (
  `id` bigint(11) NOT NULL AUTO_INCREMENT,
  `order_id` int(11) NOT NULL,
  `panel_id` int(11) NOT NULL,
  `db` varchar(500) NOT NULL,
  `link` varchar(1000) NOT NULL,
  `type` int(11) NOT NULL,
  `task` int(11) NOT NULL,
  `status` int(11) NOT NULL,
  `auto_complete` tinyint(4) NOT NULL DEFAULT '0',
  `created_at` int(11) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

ALTER TABLE `auto_orders_start_count`
  ADD KEY `idx_status_type` (`status`,`type`);


CREATE TABLE `panel_modules` (
  `id` int(11) NOT NULL,
  `panel_id` int(11) NOT NULL,
  `module_id` int(11) NOT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '0',
  `form` json DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;


ALTER TABLE `panel_modules`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_modules_panel_id` (`panel_id`) USING BTREE;


CREATE TABLE `panel_service_update` (
  `id` int(10) UNSIGNED NOT NULL,
  `provider_id` varchar(1000) NOT NULL DEFAULT '',
  `service_id` int(10) UNSIGNED NOT NULL,
  `user_id` int(11) DEFAULT NULL COMMENT 'User ID',
  `rate` decimal(21,4) UNSIGNED DEFAULT NULL,
  `min` int(10) UNSIGNED DEFAULT NULL,
  `max` int(10) UNSIGNED DEFAULT NULL,
  `increment` int(11) DEFAULT NULL COMMENT 'Service increment value',
  `type` tinyint(2) NOT NULL DEFAULT '0' COMMENT '1 - edit service, 2- edit discount, 3 - edit custom rate, 4- change level, 5- edit level service discount',
  `act` tinyint(3) UNSIGNED NOT NULL DEFAULT '0' COMMENT '0-disabled, 1-enabled ',
  `status` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0-pending, 1-completed, 3-in progress',
  `run_count` int(11) NOT NULL DEFAULT '0',
  `created_at` int(10) UNSIGNED NOT NULL,
  `updated_at` int(10) UNSIGNED DEFAULT NULL,
  `processing_time` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

ALTER TABLE `panel_service_update`
  ADD PRIMARY KEY (`id`),
  ADD KEY `status` (`status`),
  ADD KEY `provider_id` (`provider_id`(768)),
  ADD KEY `status_2` (`status`,`updated_at`);

ALTER TABLE `panel_service_update`
  MODIFY `id` int(10) UNSIGNED NOT NULL AUTO_INCREMENT;

CREATE TABLE `panel_service_sync_errors` (
  `id` bigint(20) NOT NULL,
  `panel_id` int(11) NOT NULL,
  `provider_id` int(11) NOT NULL,
  `service_id` int(11) NOT NULL,
  `provider_service_id` int(11) NOT NULL,
  `provider_rate` decimal(21,7) NOT NULL,
  `provider_rate_counted` decimal(21,4) NOT NULL,
  `created_at` int(11) NOT NULL,
  `additional_data` JSON DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

ALTER TABLE `panel_service_sync_errors`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idxpanel_service_id` (`panel_id`,`service_id`);

ALTER TABLE `panel_service_sync_errors`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;