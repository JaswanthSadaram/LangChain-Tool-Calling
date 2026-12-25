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
    print("Line 34: ", status)
    return [companies, {"Agent Asked for": status}]


class FindApplication(BaseModel):
    companyName: str = Field(description="Name of the Application")


@tool(args_schema=FindApplication)
def find_application(companyName: str):
    """Finds the Application based on the Company Name"""
    return companies[companyName] | None


class UpdateStatus(BaseModel):
    companyName: str = Field(
        description="Application is identified with the companyName")
    newStatus: Literal["Viewed", "Selected", "Rejected", "Applied"] = Field(
        description="New Status to be updated")


@tool(args_schema=UpdateStatus)
def update_status(companyName: str, newStatus: Literal["Viewed", "Selected", "Rejected", "Applied"]):
    """Updates the Status of the desired ApplicationId"""
    application = companies[companyName]
    print(application)
    return f"Status of the Application {companyName} is Updated to {newStatus}"


class DeleteApplication(BaseModel):
    companyName: str = Field(
        description="Application is identified with the companyName")
    approved: bool = Field(description="Is Deletion Approved")


@tool(args_schema=DeleteApplication)
def delete_application(companyName: str, approved: bool = False):
    """Deletes the Application from the Databases if Approved by the Human."""
    if approved:
        return f"{companyName} Deleted Sucessfully!"
    elif approved == False:
        return "Unable to delete due to Unapproved Request"


class ApprovalRequestForApplicationDeletion(BaseModel):
    companyName: str = Field(
        description="Application is identified with the companyName")


@tool(args_schema=ApprovalRequestForApplicationDeletion)
def delete_application(companyName: str):
    """Requests Human Approval for deletion of the Application. Use this to request approval from human for deleting an application. Y=yes and N=No"""

    approval = input(f'Delete Application {companyName}? Y-yes/N-No: ')
    return approval
