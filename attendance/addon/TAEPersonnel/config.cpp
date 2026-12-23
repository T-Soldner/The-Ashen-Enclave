class CfgPatches {
    class TAEPersonnel {
        name = "TAE Server Personnel";
        requiredAddons[] = {"TAEObjects"};
        units[] = {};
        weapons[] = {};
    };
};
class CfgFunctions {
    class TAEPersonnel {
        class Data {
            file = "\TAEPersonnel\functions";
            class refresh {};
        };
    };
};
