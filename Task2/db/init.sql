CREATE TABLE books (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title varchar(200) NOT NULL,
    author varchar(120) NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
