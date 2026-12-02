-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: clinical_trial_emissions
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `emission_category`
--

DROP TABLE IF EXISTS `emission_category`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `emission_category` (
  `category_id` int NOT NULL AUTO_INCREMENT,
  `category_name` varchar(100) NOT NULL,
  PRIMARY KEY (`category_id`),
  UNIQUE KEY `category_name` (`category_name`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `emission_category`
--

LOCK TABLES `emission_category` WRITE;
/*!40000 ALTER TABLE `emission_category` DISABLE KEYS */;
INSERT INTO `emission_category` VALUES (2,'Drug Manufacturing'),(3,'Monitoring'),(4,'Patient Travel'),(5,'Sample Logistics'),(1,'Transport');
/*!40000 ALTER TABLE `emission_category` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `emission_record`
--

DROP TABLE IF EXISTS `emission_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `emission_record` (
  `emission_id` int NOT NULL AUTO_INCREMENT,
  `study_phase_id` int NOT NULL,
  `source_id` int NOT NULL,
  `co2_kg` float NOT NULL,
  PRIMARY KEY (`emission_id`),
  KEY `study_phase_id` (`study_phase_id`),
  KEY `source_id` (`source_id`),
  CONSTRAINT `emission_record_ibfk_1` FOREIGN KEY (`study_phase_id`) REFERENCES `study_phase` (`study_phase_id`),
  CONSTRAINT `emission_record_ibfk_2` FOREIGN KEY (`source_id`) REFERENCES `source_document` (`source_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `emission_record`
--

LOCK TABLES `emission_record` WRITE;
/*!40000 ALTER TABLE `emission_record` DISABLE KEYS */;
INSERT INTO `emission_record` VALUES (1,1,1,1500),(2,1,3,4000),(3,2,2,1800),(4,2,4,800),(5,3,5,1200),(6,4,6,600);
/*!40000 ALTER TABLE `emission_record` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `phase`
--

DROP TABLE IF EXISTS `phase`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `phase` (
  `phase_id` int NOT NULL AUTO_INCREMENT,
  `phase_name` varchar(50) NOT NULL,
  PRIMARY KEY (`phase_id`),
  UNIQUE KEY `phase_name` (`phase_name`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `phase`
--

LOCK TABLES `phase` WRITE;
/*!40000 ALTER TABLE `phase` DISABLE KEYS */;
INSERT INTO `phase` VALUES (1,'Phase 1'),(2,'Phase 2'),(3,'Phase 3');
/*!40000 ALTER TABLE `phase` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `source_document`
--

DROP TABLE IF EXISTS `source_document`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `source_document` (
  `source_id` int NOT NULL AUTO_INCREMENT,
  `category_id` int NOT NULL,
  `document_name` varchar(100) NOT NULL,
  `reporting_year` int NOT NULL,
  PRIMARY KEY (`source_id`),
  KEY `category_id` (`category_id`),
  CONSTRAINT `source_document_ibfk_1` FOREIGN KEY (`category_id`) REFERENCES `emission_category` (`category_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `source_document`
--

LOCK TABLES `source_document` WRITE;
/*!40000 ALTER TABLE `source_document` DISABLE KEYS */;
INSERT INTO `source_document` VALUES (1,1,'Transport_2025',2025),(2,1,'Transport_2026',2026),(3,2,'Drug_Manufacturing_2026',2026),(4,3,'Monitoring_2026',2026),(5,4,'Patient_Travel_2026',2026),(6,5,'Sample_Logistics_2026',2026);
/*!40000 ALTER TABLE `source_document` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `study`
--

DROP TABLE IF EXISTS `study`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `study` (
  `study_id` int NOT NULL AUTO_INCREMENT,
  `study_code` varchar(50) NOT NULL,
  `study_name` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`study_id`),
  UNIQUE KEY `study_code` (`study_code`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `study`
--

LOCK TABLES `study` WRITE;
/*!40000 ALTER TABLE `study` DISABLE KEYS */;
INSERT INTO `study` VALUES (1,'ABC1','Oncology Trial'),(2,'ABC2','Cardiology Trial'),(3,'ABC3','Diabetes Trial');
/*!40000 ALTER TABLE `study` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `study_phase`
--

DROP TABLE IF EXISTS `study_phase`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `study_phase` (
  `study_phase_id` int NOT NULL AUTO_INCREMENT,
  `study_id` int NOT NULL,
  `phase_id` int NOT NULL,
  `start_year` int DEFAULT NULL,
  `end_year` int DEFAULT NULL,
  PRIMARY KEY (`study_phase_id`),
  KEY `study_id` (`study_id`),
  KEY `phase_id` (`phase_id`),
  CONSTRAINT `study_phase_ibfk_1` FOREIGN KEY (`study_id`) REFERENCES `study` (`study_id`),
  CONSTRAINT `study_phase_ibfk_2` FOREIGN KEY (`phase_id`) REFERENCES `phase` (`phase_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `study_phase`
--

LOCK TABLES `study_phase` WRITE;
/*!40000 ALTER TABLE `study_phase` DISABLE KEYS */;
INSERT INTO `study_phase` VALUES (1,1,1,2025,2026),(2,1,2,2026,2027),(3,2,2,2025,2027),(4,3,3,2026,2028);
/*!40000 ALTER TABLE `study_phase` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-02 13:26:48
