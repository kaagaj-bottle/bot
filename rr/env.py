from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(BaseSettings):
    # NOTE: we are intententionally storing credentials
    # in code because the code as well as the package
    # repository is private
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    MANAGER_URL: str = "https://rr.sandbox.com.np"
    MANAGER_AUTH_TOKEN: str = "a7af994fc755f2de5f32b1c03c40e77d"


ENV = Environment()
