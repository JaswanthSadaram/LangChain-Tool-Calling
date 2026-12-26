from langchain.tools import tool
from pydantic import Field, BaseModel
from typing import Literal

companies = {}


class NewApplication(BaseModel):
    company: str = Field(description="Name of the Applied Company")
    role: str = Field(description="Role Applied For")
    source: str = Field(description="Application Source")
    appliedOnDate: str = Field(
        description="Applied-on date in 'dd-month_name,full_year' format")
    status: Literal["Viewed", "Selected", "Rejected", "Applied"] = Field(
        description="Status of the Application")


@tool(args_schema=NewApplication)
def add_application(company: str, role: str, source: str, appliedOnDate: str, status: str) -> str:
    """Adds New Application to the database. Use this to Add New Job Application to the jobs-applied List"""
    companies[company] = {"company": company, "role": role,
                          "source": source, "appliedOnDate": appliedOnDate, "status": status}
    return "New Job is sucesfully Added"


class ListApplications(BaseModel):
    status: Literal["Viewed", "Selected", "Rejected", "Applied"] = Field(
        description="Desired Status")


@tool(args_schema=ListApplications)
def list_applications(status: str) -> list[object]:
    """Returns all the applications having the desired status"""
    return [app for app in companies.values() if app["status"] == status]


class FindApplication(BaseModel):
    companyName: str = Field(description="Name of the Application")


@tool(args_schema=FindApplication)
def find_application(companyName: str):
    """Finds the Application based on the Company Name"""
    application = companies.get(companyName)
    if application is None:
        return f"No application found for {companyName}"
    return application


class UpdateStatus(BaseModel):
    companyName: str = Field(
        description="Application is identified with the companyName")
    newStatus: Literal["Viewed", "Selected", "Rejected", "Applied"] = Field(
        description="New Status to be updated")


@tool(args_schema=UpdateStatus)
def update_status(companyName: str, newStatus: Literal["Viewed", "Selected", "Rejected", "Applied"]):
    """Updates the Status of the desired ApplicationId"""
    application = companies.get(companyName)
    if application is None:
        return f"No application found for {companyName}"
    application["status"] = newStatus
    return f"Status of the Application {companyName} is Updated to {newStatus}"


class DeleteApplication(BaseModel):
    companyName: str = Field(
        description="Application is identified with the companyName")


@tool(args_schema=DeleteApplication)
def delete_application(companyName: str):
    """Deletes the Application based on the Company Name. Asks the human for approval before deleting."""
    if companyName not in companies:
        return f"No application found for {companyName}"

    approval = input(f'Delete Application {companyName}? Y-yes/N-No: ')
    if approval.strip().lower() not in ("y", "yes"):
        return f"Deletion of {companyName} was not approved. Nothing was deleted."

    del companies[companyName]
    return f"{companyName} was deleted successfully"
