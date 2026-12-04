#include <Eigen/Dense>
#include <chrono>
#include <cpr/cpr.h>
#include <iostream>
#include <nlohmann/json.hpp>
#include <string>

using json = nlohmann::json;

class Task {
public:
  int identifier;
  int size;
  Eigen::MatrixXd a;
  Eigen::VectorXd b;
  Eigen::VectorXd x;
  double time;

  Task(int size) {
    this->identifier = 0;
    this->size = size;
    this->a = Eigen::MatrixXd::Random(size, size);
    this->b = Eigen::VectorXd::Random(size);
    this->x = Eigen::VectorXd::Zero(size);
    this->time = 0.0;
  }

  Task(const json &data) {
    this->identifier = data["identifier"];
    this->size = data["size"];
    this->time = data["time"];
    this->a = Eigen::MatrixXd(size, size);
    this->b = Eigen::VectorXd(size);
    this->x = Eigen::VectorXd::Zero(size);

    for (int i = 0; i < size; i++) {
      this->b(i) = data["b"][i];
      for (int j = 0; j < size; j++) {
        this->a(i, j) = data["a"][i][j];
      }
    }
  }

  void work() {
    auto start = std::chrono::steady_clock::now();
    x = a.lu().solve(b);
    auto end = std::chrono::steady_clock::now();
    time = std::chrono::duration<double>(end - start).count();
  }

  json to_json() {
    json data;
    data["identifier"] = identifier;
    data["size"] = size;
    data["time"] = time;
    data["a"] = json::array();
    data["b"] = json::array();
    data["x"] = json::array();

    for (int i = 0; i < size; i++) {
      json row = json::array();
      for (int j = 0; j < size; j++) {
        row.push_back(a(i, j));
      }
      data["a"].push_back(row);
      data["b"].push_back(b(i));
      data["x"].push_back(x(i));
    }
    return data;
  }
};

int main() {
  std::string url = "http://127.0.0.1:8000";

  while (true) {
    cpr::Response r = cpr::Get(cpr::Url{url});
    if (r.status_code != 200) {
      std::cerr << "Erreur GET: " << r.status_code << std::endl;
      break;
    }

    json data = json::parse(r.text);
    Task task(data);
    task.work();
    std::cout << "Tache " << task.identifier << ": " << task.time << "s\n";

    std::string body = task.to_json().dump();
    cpr::Header headers{{"Content-Type", "application/json"}};
    cpr::Post(cpr::Url{url}, cpr::Body{body}, headers);
  }

  return 0;
}
