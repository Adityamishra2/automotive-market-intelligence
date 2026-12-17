--
-- PostgreSQL database dump
--

\restrict 0zZruXiHv04xwe1eaQaPllET2jcL1hT34ohSnMoMeQFpIzOPvGnMNXVv3phULqp

-- Dumped from database version 18.4
-- Dumped by pg_dump version 18.4

-- Started on 2026-12-17 19:47:34

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_table_access_method = heap;

--
-- TOC entry 219 (class 1259 OID 24650)
-- Name: dim_date; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.dim_date (
    date_id integer NOT NULL,
    full_date date NOT NULL,
    year integer NOT NULL,
    month_number integer NOT NULL,
    month_name character varying(15),
    quarter integer
);


--
-- TOC entry 223 (class 1259 OID 24674)
-- Name: dim_fuel; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.dim_fuel (
    fuel_id integer NOT NULL,
    fuel_type character varying(50) NOT NULL
);


--
-- TOC entry 222 (class 1259 OID 24673)
-- Name: dim_fuel_fuel_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.dim_fuel_fuel_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 4944 (class 0 OID 0)
-- Dependencies: 222
-- Name: dim_fuel_fuel_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.dim_fuel_fuel_id_seq OWNED BY public.dim_fuel.fuel_id;


--
-- TOC entry 221 (class 1259 OID 24662)
-- Name: dim_maker; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.dim_maker (
    maker_id integer NOT NULL,
    original_maker character varying(255) NOT NULL,
    mapped_make character varying(100) NOT NULL
);


--
-- TOC entry 220 (class 1259 OID 24661)
-- Name: dim_maker_maker_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.dim_maker_maker_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 4945 (class 0 OID 0)
-- Dependencies: 220
-- Name: dim_maker_maker_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.dim_maker_maker_id_seq OWNED BY public.dim_maker.maker_id;


--
-- TOC entry 225 (class 1259 OID 24685)
-- Name: fact_registrations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.fact_registrations (
    registration_id bigint NOT NULL,
    date_id integer NOT NULL,
    maker_id integer NOT NULL,
    fuel_id integer NOT NULL,
    registration_volume bigint NOT NULL,
    CONSTRAINT fact_registrations_registration_volume_check CHECK ((registration_volume >= 0))
);


--
-- TOC entry 224 (class 1259 OID 24684)
-- Name: fact_registrations_registration_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.fact_registrations_registration_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 4946 (class 0 OID 0)
-- Dependencies: 224
-- Name: fact_registrations_registration_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.fact_registrations_registration_id_seq OWNED BY public.fact_registrations.registration_id;


--
-- TOC entry 4770 (class 2604 OID 24677)
-- Name: dim_fuel fuel_id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dim_fuel ALTER COLUMN fuel_id SET DEFAULT nextval('public.dim_fuel_fuel_id_seq'::regclass);


--
-- TOC entry 4769 (class 2604 OID 24665)
-- Name: dim_maker maker_id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dim_maker ALTER COLUMN maker_id SET DEFAULT nextval('public.dim_maker_maker_id_seq'::regclass);


--
-- TOC entry 4771 (class 2604 OID 24688)
-- Name: fact_registrations registration_id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fact_registrations ALTER COLUMN registration_id SET DEFAULT nextval('public.fact_registrations_registration_id_seq'::regclass);


--
-- TOC entry 4774 (class 2606 OID 24660)
-- Name: dim_date dim_date_full_date_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dim_date
    ADD CONSTRAINT dim_date_full_date_key UNIQUE (full_date);


--
-- TOC entry 4776 (class 2606 OID 24658)
-- Name: dim_date dim_date_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dim_date
    ADD CONSTRAINT dim_date_pkey PRIMARY KEY (date_id);


--
-- TOC entry 4782 (class 2606 OID 24683)
-- Name: dim_fuel dim_fuel_fuel_type_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dim_fuel
    ADD CONSTRAINT dim_fuel_fuel_type_key UNIQUE (fuel_type);


--
-- TOC entry 4784 (class 2606 OID 24681)
-- Name: dim_fuel dim_fuel_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dim_fuel
    ADD CONSTRAINT dim_fuel_pkey PRIMARY KEY (fuel_id);


--
-- TOC entry 4778 (class 2606 OID 24672)
-- Name: dim_maker dim_maker_original_maker_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dim_maker
    ADD CONSTRAINT dim_maker_original_maker_key UNIQUE (original_maker);


--
-- TOC entry 4780 (class 2606 OID 24670)
-- Name: dim_maker dim_maker_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dim_maker
    ADD CONSTRAINT dim_maker_pkey PRIMARY KEY (maker_id);


--
-- TOC entry 4786 (class 2606 OID 24698)
-- Name: fact_registrations fact_registrations_date_id_maker_id_fuel_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fact_registrations
    ADD CONSTRAINT fact_registrations_date_id_maker_id_fuel_id_key UNIQUE (date_id, maker_id, fuel_id);


--
-- TOC entry 4788 (class 2606 OID 24696)
-- Name: fact_registrations fact_registrations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fact_registrations
    ADD CONSTRAINT fact_registrations_pkey PRIMARY KEY (registration_id);


--
-- TOC entry 4789 (class 2606 OID 24699)
-- Name: fact_registrations fact_registrations_date_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fact_registrations
    ADD CONSTRAINT fact_registrations_date_id_fkey FOREIGN KEY (date_id) REFERENCES public.dim_date(date_id);


--
-- TOC entry 4790 (class 2606 OID 24709)
-- Name: fact_registrations fact_registrations_fuel_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fact_registrations
    ADD CONSTRAINT fact_registrations_fuel_id_fkey FOREIGN KEY (fuel_id) REFERENCES public.dim_fuel(fuel_id);


--
-- TOC entry 4791 (class 2606 OID 24704)
-- Name: fact_registrations fact_registrations_maker_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fact_registrations
    ADD CONSTRAINT fact_registrations_maker_id_fkey FOREIGN KEY (maker_id) REFERENCES public.dim_maker(maker_id);


-- Completed on 2026-12-17 19:47:34

--
-- PostgreSQL database dump complete
--

\unrestrict 0zZruXiHv04xwe1eaQaPllET2jcL1hT34ohSnMoMeQFpIzOPvGnMNXVv3phULqp

